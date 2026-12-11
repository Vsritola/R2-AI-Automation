# Where the files are, and how to get back to a clean machine

Read this before you hand the machine back. Some of what the product writes **survives an
uninstall on purpose**, and somebody who does not know that will either leave a customer's
source behind or delete a backup they wanted.

---

## 1. Everything the product writes

All of it is under `%LOCALAPPDATA%\AutomationAI`, per user. Nothing is written to
`Program Files`, nothing to the registry beyond the uninstall entry, and nothing outside
the user profile.

| Path | What it holds | Survives uninstall? |
|---|---|---|
| `app-v4.0.0\` | The installed product — the launcher and the bundled backend; 566 files as measured at 1.0.0, not re-measured at 2.0.0, 3.0.0 or 4.0.0 | **No** — removed by the uninstaller |
| `workspace\projects\<name>\` | The product's **copy** of each project you added | **Yes** |
| `data\backups\<job-id>\` | Every file as it was immediately **before** an apply | **Yes** |
| `data\export-backups\<name>-<timestamp>\` | The files an export **replaced** in the destination folder | **Yes** |
| `data\` (the rest) | The jobs database, results, and the encrypted credential store | **Yes** |
| `logs\` | The launcher's log files | **Yes** |

**Why the workspace survives, and why that is right.** It sits outside the
version-numbered install folder deliberately. An upgrade installs beside the old version
and leaves your projects and your backups alone; an uninstall leaves them alone too. The
alternative — a workspace inside the install folder — is what an earlier release did, and it
stranded a tester's project inside a folder the uninstaller deleted.

**An upgrade does not remove the version it replaces.** The installer declares
`UsePreviousAppDir=no`, so it installs into a folder named for the new version rather than
reusing the old one — the reason is in `01-INSTALL.md` §2. Inno Setup records one uninstall
entry per application and it now points at the new folder, so the older `app-v…` folder is
left behind with nothing registered to remove it. **Uninstall the old version before
upgrading**, or delete the leftover folder by hand afterwards; it holds only installed
product files, and everything in the table above marked *Yes* lives outside it.

**Neither backup folder is pruned to make room for the other.** They grow. On a machine
that will see heavy use that is worth knowing; on a test machine it is not a problem.

---

## 2. If you are leaving the product installed

Do these three things before you walk away:

1. **Export anything worth keeping.** The tool works on its copy. A change applied in T14
   and never exported exists only in the workspace.
2. **Check whether a credential was stored.** If one was, it is encrypted to *this Windows
   account* on *this machine* and is useless anywhere else — but it is still a stored
   secret and whoever owns the machine should know it is there.
3. **Note the install path and the log path** in the results form, so the next person does
   not have to rediscover them.

---

## 3. Removing the product

### 3.1 The application

Settings → Apps → **AutomationAI** → Uninstall. Or run the uninstaller in
`%LOCALAPPDATA%\AutomationAI\app-v4.0.0`.

This removes the installed files — 566 of them as measured at 1.0.0, not re-measured at
2.0.0, 3.0.0 or 4.0.0 — and the Start-menu entry. **It leaves everything in the table above marked
*Yes*.**

### 3.2 The data, if you want the machine genuinely clean

**Look before you delete.** This removes the workspace copies of every project, both kinds
of backup, the jobs database and the encrypted credential store. If any change was applied
and not exported, this is where it goes.

```powershell
Get-ChildItem "$env:LOCALAPPDATA\AutomationAI" -Recurse -File | Measure-Object -Property Length -Sum
```

Then, once you are satisfied:

```powershell
Remove-Item "$env:LOCALAPPDATA\AutomationAI" -Recurse -Force
```

### 3.3 The environment variables

If you set the provider variables in `02-PROVIDER-SETUP.md`, remove them at the scope you
set them:

- **User scope:** Settings → System → About → Advanced system settings → Environment
  Variables → the *User variables* list.
- They are the ones beginning `AUTOMATIONAI_`.

Leaving them does no harm to anything else on the machine, but leaving a stale endpoint
pointing at a gateway that no longer exists will confuse whoever tests next.

### 3.4 Whitelisting entries

If executables were approved for this trial, tell whoever approved them that the trial is
over. That is not something this media can do and not something to leave to be noticed.

---

## 4. Re-testing later, on the same machine

Two things bite, and both look like faults:

**The project name is taken.** **Add project** refuses rather than merging if a project of
that name is already in the workspace — deliberately, so a re-import cannot silently
discard an applied change. Delete the workspace copy first:

```powershell
Remove-Item "$env:LOCALAPPDATA\AutomationAI\workspace\projects\PlantLine" -Recurse -Force
```

**The sample has been changed.** If a previous run applied a change and exported it back
over `sample-project\PlantLine` on this media, the sample is no longer pristine and T12's
"one small hunk" expectation may not hold. Check the media against
`setup\SHA256SUMS.txt` — that is exactly what it is for — and take a fresh copy if it
differs.
