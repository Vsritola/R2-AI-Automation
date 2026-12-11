# Before you go

**Read this off-site, before you travel.** Every item here can invalidate the visit, and
every one of them is cheaper to settle from your desk than from a chair in somebody's
plant room.

Work down it. Tick each box. Anything you cannot tick is a question to answer **now**, not
a thing to find out on site.

---

## 1. The machine

| ☐ | Requirement | How to check | If it is wrong |
|---|---|---|---|
| ☐ | **Windows, 64-bit** | `winver`, and System > About > System type | 32-bit will not run this. The installer is `x64` only |
| ☐ | **About 700 MB free** on the system drive | The install places 566 files under `%LOCALAPPDATA%` | Free space, or stop |
| ☐ | **The account you will test as can write to `%LOCALAPPDATA%`** | Create a file there | A redirected or locked-down profile changes everything below. Settle it first |
| ☐ | **You know which Windows account the testing happens under** | Ask | This is the single most common cause of a wasted return trip. See section 4 |

**No .NET runtime is needed and no Python is needed.** The launcher is published
self-contained and the backend is a frozen bundle; both carry their own runtimes. If
somebody tells you to install .NET first, they are describing a different product.

## 2. Approvals, if the machine is locked down

If the machine runs Bit9 / Carbon Black App Control or any default-deny application
whitelisting, **two executables need approval**, and asking for them takes longer than the
visit does:

1. `AutomationAI.exe` — the launcher, and the only Start-menu shortcut.
2. `AutomationAIBackend.exe` — in the `backend\` subfolder of the install directory. The
   launcher starts it as a child process. Blocked, the launcher shows a startup failure and
   nothing else works.

`setup\manifest.json` on this media lists the SHA-256 of every file the installer places,
which is what whitelisting by hash needs. Hand it over with the request.

**A third executable, `python.exe`, is needed only if you have to store an API key** — see
section 3. If the gateway takes unauthenticated calls from localhost, you do not need it,
and that is by a wide margin the cheapest outcome.

> **The installer is not code-signed.** There is no publisher certificate on it, so
> whitelisting by publisher is not available and SmartScreen will warn. This is a known,
> deliberate gap, not a sign of tampering — check `setup\SHA256SUMS.txt` against the media
> if you want assurance. `01-INSTALL.md` covers what the warning looks like.

## 3. The language model — settle this before you travel

**This is the one that invalidates the trip rather than degrading it.** Everything else in
the product is local. `Generate` is not, and if it cannot reach a model the visit has
nothing to test past case T10.

| ☐ | Question | Why it decides the trip |
|---|---|---|
| ☐ | **Is there a gateway, and can it reach its upstream from that machine?** | The product only ever talks to `127.0.0.1`, so reaching the model is the gateway's problem — but a gateway that cannot reach its upstream means there is nothing to test |
| ☐ | **Does the gateway need a key from its callers?** | If it accepts unauthenticated calls from localhost, you store no key, need no Python on the machine, and have one fewer executable to get approved. Confirm this explicitly — do not assume it |
| ☐ | **What is the gateway's own name for the model?** | Take it from the gateway's model list. A guess comes back as a 404 or "unknown model" from the gateway, which reads like the product is misconfigured |
| ☐ | **What context length does that model accept?** | The shipped default is Claude-scale and far larger than most alternatives take. Left wrong, requests fail on size and it looks like a product bug |

The values themselves, and what each one does when it is wrong, are in
`reference\target-machine-setup.md` **section 3**. Take that table with you; it is the
authority and this page deliberately does not copy it, because a copied table drifts.

## 4. The account trap — read this twice

**If the gateway needs a key, the key must be stored while logged in as the account that
will run the product.** The credential store uses Windows DPAPI at *current-user* scope by
deliberate design. Ciphertext written by an administrator account is unreadable by the
tester's account, and the failure does not appear at setup time — it appears later, at
generation time, as a missing or unreadable credential.

**Do not store the key from an elevated "run as administrator" console** unless the tester
*is* that account.

The same applies to the environment variables in section 3: set them at **user scope for
the tester's account**, or at machine scope. Set for the wrong user, they simply are not
there.

## 5. What to bring

| ☐ | Item |
|---|---|
| ☐ | This media |
| ☐ | The four values from section 3 (endpoint, model name, context length, and whether a key is needed) |
| ☐ | The credential **name** if one is being used — never the key itself on this media |
| ☐ | A printed or on-screen copy of `TEST-RESULTS-FORM.md` |
| ☐ | A way to get the results file back off the machine |

**No API key or credential of any kind travels on this media**, and none may be added to
it. Keys are typed on the target machine at setup time, into the encrypted store, under
the tester's own account.

## 6. What you are testing, and what you are not

**You are testing:** that the product installs and starts on a machine that is not the one
it was built on; that it reads a real TwinCAT project without damaging it; that the graph,
the source view and the diff are truthful; that a generated change applies cleanly and
exports back out; and that every refusal explains itself.

**You are not testing:** anything in `reference\README.md`'s *What v1.0 does not do*
table. Read it once before you start. Bit9 compliance, a WPF desktop client, languages
other than Structured Text, multi-agent generation and a settings screen are all
deliberately absent, each by a recorded decision. **Reporting one of them as a defect
costs somebody a day**; reporting something genuinely missing is exactly what this trip is
for.
