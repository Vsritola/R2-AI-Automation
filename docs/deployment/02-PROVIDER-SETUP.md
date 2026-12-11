# Setting up the language model

**This is the step that decides whether the visit succeeds.** Everything else in the
product is local and self-contained. `Generate` is not.

The failure mode is what makes this page necessary: a product that is not configured here
still installs, still starts, still looks completely healthy, and then does not work — and
it presents as *"generation is broken"* rather than as *"nobody set four variables."*

---

## 1. Which path are you on?

Answer this first. Everything below branches on it.

| If… | Then | Section |
|---|---|---|
| There is a local OpenAI-compatible gateway (LiteLLM or similar) | **This is the intended path for this release.** | §2 |
| There is no gateway, but the machine has the Claude Code CLI installed and signed in | Fallback. Works, but see the warning in §4 | §4 |
| Neither | **Stop.** Cases T11 onward cannot pass. Do everything up to T10 and record the rest as blocked | §5 |

Do not guess. If you do not know, that question belonged to `00-BEFORE-YOU-GO.md` §3 and
is cheaper to answer by phone than by trial.

## 2. The gateway path

### 2.1 Set four environment variables

Set them at **user scope for the account that will run the product**, or at machine scope.

**The variable names, the values, and — most usefully — what each one does when it is
wrong are in `reference\target-machine-setup.md` section 3.** Open that table and work
from it. This page deliberately does not copy it: a copied table drifts out of step with
the one that is maintained, and the consequence column is the half you actually need.

Two things that table will tell you and that are worth knowing before you read it, because
they are the two mistakes people make:

- **The endpoint is the gateway's *base* URL.** Do not append `/chat/completions` — the
  product appends it. Including it gives you a doubled suffix and a 404 that reads exactly
  like the gateway being down.
- **The context length default is Claude-scale**, far larger than most alternatives accept.
  Left at the default, the product builds a context bundle the gateway rejects, and the
  failure looks like a size bug in the product.

### 2.2 Sign out and back in

**Do not skip this.** A running Explorer session does not pick up new user-scope
variables, and the launcher inherits from whatever started it. Setting the variables and
then starting the product from an already-open session gives you a product running with
the old, empty environment — which is indistinguishable from having set nothing at all.

### 2.3 Prove the variables arrived

Start **AutomationAI** and read the **LLM provider** line in the launcher window.

| It says | Meaning |
|---|---|
| `openai_compatible` | The variables reached the process. Continue |
| `anthropic_cli (default)` | **They did not.** Sign out and back in. If it still says this, they were set for a different account or a different scope |

This line is the check. It is a one-second read and it is the difference between finding
the problem now and finding it at case T11 with a tester waiting.

### 2.4 A key, only if the gateway needs one

If the gateway accepts unauthenticated requests from localhost, **you are done** — leave
the credential variable unset, and skip the rest of this section. That is the cheapest
outcome: no key stored, no Python needed on the machine, one fewer executable to get
approved.

If a key is required, `reference\target-machine-setup.md` section 5.1 is the procedure,
and **two conditions must both hold or the key silently will not be readable**:

1. it is stored while logged in as the account that will run the product — the store is
   DPAPI at current-user scope by design; and
2. it is stored with the same data directory the launcher will use.

Note that storing a key needs a Python 3.11 environment and the product's source on the
machine — **neither of which is on this media**, deliberately. If you did not plan for
that, you are on the unauthenticated path or you are not testing generation today.

## 3. Check what would be sent, before anything is sent

Before you press **Generate** on a machine holding code that matters, use the page's
**Show the exact text that will be sent** button in section 4. It reports what a
generation would send, without sending it.

This is worth doing once on any customer machine even if you are confident. It converts
"we think it only sends the selection" into something the person whose code it is can
read. Test case **T10** does exactly this and is deliberately placed before T11.

## 4. The fallback path, and why it is a fallback

With no `AUTOMATIONAI_LLM_*` variables set, the product uses its built-in default: it
delegates to the **Claude Code CLI** installed on the machine. That transport holds no key
of its own and needs two things, **neither of which the installer provides and neither of
which can be set up from the product's interface**:

1. a `claude` executable on `PATH`, resolved by name — on a development machine that lands
   under the user profile, not under `Program Files` and not inside the install folder. **A
   clean machine has no such file**, and generation then fails as a configuration error;
2. an already-signed-in CLI session.

Both are per-user, both sit outside the install directory, and on a locked-down machine
`claude.exe` would need approving as well.

> **A caution from the record.** The last full drill on a development machine ran with the
> provider line reading `anthropic_cli (default)` — exactly the state §2.3 tells you to
> reject — and generated successfully *only* because that machine happened to carry the
> CLI. It proves the product works when installed. It proves nothing about a machine that
> does not have the CLI. Do not let a green result on a development box stand in for this
> one.

## 5. If there is no provider at all

Say so plainly in the results form and stop at **T10**. Do not improvise a provider on
site, do not install a CLI to get past the step, and do not disable authentication to see
if it helps.

Cases T1 to T10 are a real result: they cover install, launch, ingest, the graph, the
source view, the refusals and the report of what would be sent. That is most of the
product, and a clean run of it with T11 to T16 marked **blocked — no provider** is a far
more useful thing to bring back than a rushed configuration nobody can reproduce.

## 6. If generation is flaky rather than dead

Suspect these in this order — the full version, with the code references, is
`reference\target-machine-setup.md` section 8:

1. **Structured output falls back to prompt-and-retry.** JSON mode is off by default and
   nothing turns it on. It works; it is the less reliable path. **This is a known,
   recorded gap with no toggle. Do not improvise one on the machine.**
2. **Context length** — confirm the value actually reached the process.
3. **The endpoint suffix** — a doubled `/chat/completions` gives a 404 from the gateway.
4. **The credential** — an unreadable or missing key reports as a *configuration* error,
   not as an unreachable endpoint. That distinction is deliberate; use it.
5. **The gateway itself.** The product only talks to `127.0.0.1`. If the gateway cannot
   reach its upstream, every symptom above is a red herring.

The launcher names the backend log file at the bottom of its window. Read it first.
