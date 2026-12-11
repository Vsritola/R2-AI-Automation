# Test results — AutomationAI v1.0

**Fill this in as you go, not at the end.** Copy it off the machine when you are done.

---

## The machine and the run

| Field | Value |
|---|---|
| Date | |
| Tester | |
| Machine / site | |
| Windows version (`winver`) | |
| Windows account tested under | |
| Package built from (`setup\PACKAGE-INFO.txt`, commit line) | |
| Installer SHA-256 matched `SHA256SUMS.txt`? | ☐ yes ☐ no ☐ not checked |
| Install path | |
| Launcher log path | |

## The provider

| Field | Value |
|---|---|
| Path taken | ☐ gateway ☐ Claude CLI ☐ **none — T11 to T16 blocked** |
| Provider line in the launcher read | |
| Signed out and back in after setting variables? | ☐ yes ☐ no |
| Gateway endpoint (no key, no secrets) | |
| Model name used | |
| Context length set | |
| Credential required? | ☐ yes ☐ no |

> **Never write a key, token or password on this form.** The session token is new every
> launch and is not a secret worth recording; an API key is, and does not belong here.

---

## Results

Mark each: **P** pass · **F** fail · **B** blocked · **S** skipped. Every row gets a mark.

| # | Case | P/F/B/S | What you saw (exact text on any failure) |
|---|---|---|---|
| T1 | Installer completes; 566 files, 96 in `backend\` | | |
| T2 | Launcher starts, backend connects on `127.0.0.1:<port>` | | |
| **T3** | **Provider line reads `openai_compatible`** ⚠ gate | | |
| T4 | Add project → `47 file(s) copied, 0 skipped` | | |
| T5 | Page opens, token accepted | | |
| T6 | Ingest → `succeeded (100%) - indexed 45 files` | | |
| **T7** | **Findings → `PLC project name: PlantLine_PLC` … `no warnings`** | | |
| T8 | Browse tree loads; diagram view works | | |
| T9 | Source view matches the real container lines | | |
| T10 | "Show the exact text that will be sent" reports honestly | | |
| T11 | Generate returns a structured change | | |
| T12 | Compare shows one small hunk; GUID and XML untouched | | |
| T13 | Confirmation names every file; Cancel writes nothing | | |
| T14 | Apply writes; backup exists under `data\backups\` | | |
| T15 | Export writes to the chosen folder | | |
| T16 | Second export writes an `export-backups\` folder first | | |
| T17 | Absolute project path refused, with a reason | | |
| T18 | Missing token refused, naming `AUTOMATIONAI_IPC_TOKEN` | | |
| T19 | Add project declines a duplicate name | | |
| T20 | Relaunch gives a new port and token; workspace survives | | |

**T7 and T12 are the two to get right.** T7 is the proof this build carries the ingest
findings fix. T12 is the product's core claim — that a change lands as one hunk with every
byte outside the edit preserved.

---

## Failures in detail

One block per failure. Attach the launcher log alongside.

**Case number:**

**What I did:**

**What I expected:**

**What happened (exact text):**

**Provider line at the time:**

**Log file attached?** ☐ yes ☐ no

---

**Case number:**

**What I did:**

**What I expected:**

**What happened (exact text):**

**Provider line at the time:**

**Log file attached?** ☐ yes ☐ no

---

## Anything else

Things that were not a failure but were worth saying — confusing wording, a step that took
longer than expected, something a real engineer would trip over, something the machine's
owner asked that this package could not answer.

Be specific. *"The token thing is annoying"* is not actionable; *"the tester had to be told
three times that the token changes every launch"* is.

<br><br><br><br>

---

## Before you leave

☐ Every row above has a mark
☐ Exact text captured for every failure
☐ Launcher log files collected
☐ Anything worth keeping was **exported** out of the workspace
☐ Machine left as agreed — installed, or cleaned per `05-UNINSTALL-AND-DATA.md`
☐ Whoever approved any whitelisting has been told the trial is over
☐ This form copied off the machine
