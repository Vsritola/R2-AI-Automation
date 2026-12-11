# Install

Ten minutes, no administrator rights, no reboot. Do section 2 before you start the
product, not after.

---

## 1. Check the media first

Optional, but it costs one command and it tells you whether what you are about to install
is what left the build machine. In PowerShell, from the root of this media:

```powershell
Get-FileHash .\setup\AutomationAI-Setup.exe -Algorithm SHA256 | Format-List
```

Compare the hash against the line for `setup/AutomationAI-Setup.exe` in
`setup\SHA256SUMS.txt`. `setup\PACKAGE-INFO.txt` records which commit the package was
built from and when.

To check the **whole media** rather than just the installer, run this from the root of the
media. It prints a line for every file that does not match, so **silence means everything
matched**:

```powershell
Get-Content .\setup\SHA256SUMS.txt | ForEach-Object { $h,$f = $_ -split ' \*',2; if ((Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash -ne $h.ToUpper()) { "MISMATCH: $f" } }
```

An absence of output being the passing result is worth stating plainly, because it is also
what a command that failed to run looks like. If you want to be sure it did something, add
`; "checked $((Get-Content .\setup\SHA256SUMS.txt).Count) files"` to the end.

## 2. Run the installer

Run `setup\AutomationAI-Setup.exe`.

**Windows will warn you.** The installer carries no publisher certificate, so you will see
*"Windows protected your PC"* with an *Unknown publisher* line. Choose **More info**, then
**Run anyway**. This is a known and deliberate gap — code signing is not in this release —
and it is not evidence of tampering; section 1 above is how you check that properly.

The installer:

- installs **per user** and asks for no elevation;
- lands in `%LOCALAPPDATA%\AutomationAI\app-v4.0.0`;
- places **566 files**, 96 of them in the `backend\` subfolder — **both counts were
  measured on the 1.0.0 package and have not been re-measured at 2.0.0, 3.0.0 or 4.0.0**
  (records `0106` decision 6, `0120`, and the 4.0.0 cut, block `P16-L`). 2.0.0, 3.0.0 and
  4.0.0 added backend modules — 3.0.0 also bundles the NuSMV engine, and 4.0.0 the
  simulation-in-the-loop modules — so expect more; record what you actually see;
- creates one Start-menu entry, **AutomationAI**.

Note the install path down. `05-UNINSTALL-AND-DATA.md` needs it, and so does anyone
raising a whitelisting request.

**If this machine already has an older AutomationAI, uninstall it first** —
`05-UNINSTALL-AND-DATA.md` §3.1 is the procedure. The installer declares
`UsePreviousAppDir=no`, so it always installs into the folder named for the version being
installed instead of reusing the previous one. Without that directive Inno Setup's defaults
would have put these files into a folder still named for the version already installed,
**without showing you a destination page at all**. The cost of the directive is the other side of the same coin: if
you do not uninstall first, the old `app-v…` folder stays on disk and the Windows uninstall
entry now points at the new folder, so nothing will ever remove the old one for you.

> **Two different numbers, and that is correct.** The folder is named for the *package*
> version — `4.0.0`. The `1.0.0` the backend reports in its handshake is the *IPC contract*
> version — the shape of the local API the page talks to. They read the same until the
> 2.0.0 cut, by coincidence rather than coupling, and have disagreed at every cut since,
> 4.0.0 included; neither tracks the other. `reference\getting-started.md` §2 explains it
> in full.

### If you need it unattended

```powershell
.\setup\AutomationAI-Setup.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG=$env:TEMP\automationai-install.log
```

The log names every file placed, which is useful evidence if the install is ever
questioned.

## 3. Configure the provider — before first use

**Go and do `02-PROVIDER-SETUP.md` now, then come back.**

It is tempting to start the product first and configure it later. Do not: the environment
variables are read by the backend when the launcher starts it, and a launcher already
running has already inherited the old environment. Configuring first saves you a sign-out
cycle.

## 4. First launch

Start **AutomationAI** from the Start menu. One window opens — this is the **launcher**,
not the tool.

Check these four things, in order, before you touch anything:

| # | What to look at | What it should say |
|---|---|---|
| 1 | The backend state line | `Backend connected on 127.0.0.1:<port>`. The port is different every launch — that is by design, the OS assigns it |
| 2 | The LLM provider line | **`openai_compatible`.** If it reads `anthropic_cli (default)`, your variables did not reach the process — sign out and back in. Do not proceed past this |
| 3 | The session token | A long value, new on every launch |
| 4 | The log file path, at the bottom of the window | Note it. It is the first place to look if anything fails |

The **Open AutomationAI** button stays disabled until the backend has reported a real
port. If it never enables, a banner appears with the reason and a **Retry** action, and it
names the log file. That banner is the product working correctly — it is telling you
something rather than hanging.

## 5. Add the sample project

Press **Add project** and choose `sample-project\PlantLine` from this media.

The window should report:

```
Added "PlantLine": 47 file(s) copied, 0 skipped. Type PlantLine into the page's project field.
```

**A skipped count of zero is what you want here**, and this sample is chosen so that it
is. On a real project a non-zero skipped count is normal — only `.TcPOU`, `.TcDUT`,
`.TcGVL` and the two TwinCAT project files are copied, because those are the only files
the tool reads. A **copied** count of zero is a refusal, not a success, and the window
says so.

Your folder is only ever read. The copy lands in
`%LOCALAPPDATA%\AutomationAI\workspace\projects\PlantLine`.

> **Add project refuses rather than merges** if a project of that name is already in the
> workspace. That refusal is deliberate — it stops a second import silently discarding a
> change you already applied. To re-import, delete the workspace copy first.

## 6. Open the page

Press **Copy token**, then **Open AutomationAI**. Your browser opens on `127.0.0.1` at the
port from step 4.

Paste the token into the page's **Session token** field, in section 1 of the page.

**The paste is expected, every launch.** The token is deliberately not carried in the URL
and is not injected into the page; it survives a reload and dies with the tab. If you are
about to write "you should not have to paste a token" in the results form, note that four
alternatives were considered and refused on record — `reference\target-machine-setup.md`
§9 lists them with reasons.

## Now go to the test plan

`03-TEST-PLAN.md`. It starts by re-checking the steps above as cases T1 to T4, so nothing
you have just done is wasted — you are recording it, which is the part that comes back.
