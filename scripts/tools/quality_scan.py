"""quality_scan.py -- the burn-in detector (TE-S0).

`docs/plans/token-economy/audit/pass10.py` promoted to a tool, per
DEPLOYMENT_AND_VERIFICATION.md section 3.2, with the four things that document and
decision 0166 require of it and the audit script did not have:

  1. a WINDOW (`--since` / `--until`), specified by date or session id and never
     by block count (0166 decision 11);
  2. a pooled POISSON UPPER BOUND beside every rate, so "elevated" means
     something a number can decide;
  3. BOTH DENOMINATORS -- sessions and blocks (0166 decision 11). Section 2.1 of
     the deployment document proves its statistical power in sessions and
     section 5 spends that power in blocks, and nothing in either document
     reconciles the two units. 0166 C3 does: a block is 1.70 sessions;
  4. signatures scoped to an ERROR CONTEXT rather than a bare mention
     (section 3.3), which is the whole reason the audit script could not ship
     as-is: `pwsh` and the MSYS rewrite were matched by substring, so a session
     that merely read CLAUDE.md counted as a firing.

WHY THE CORPUS IS LIVE, AND WHAT THAT MEANS FOR "REPRODUCING" A BASELINE.
The transcripts under ~/.claude/projects/<project> are appended to while this
tool runs -- by the very session running it. Re-running the audit script today
therefore does NOT reproduce `audit/reports/pass10.txt` exactly, and a tool that
claimed it did would be lying about arithmetic. `--compat` exists for this:
it reproduces pass10.py's patterns and counting rules exactly, so the two can be
run at the SAME MOMENT over the SAME corpus and compared to the digit. Drift
against the committed report is then a fact about the corpus, not about either
tool, and TE-S0's evidence tabulates it.

THREE LIMITS, stated because a reader who does not know them will over-read a
number:

  1. A signature counts TOOL RESULTS in which it fired, not distinct incidents.
     One command that prints the same error twice counts twice.
  2. Precision is measured by hand (section 3.3) and recorded in PRECISION
     below. A signature under 50% is printed INDICATIVE ONLY and must not gate
     a stage. The tool cannot re-measure its own precision; a later session that
     changes a pattern must re-sample it and update that table in the same edit.
  3. `hard errors` is is_error on a tool result, which is the harness's own
     verdict, not this tool's. A command that fails and reports success -- the
     failure shape this repository fears most -- is invisible to it.

Pure Python 3.11 standard library, like every other tool under scripts/tools/.
"""

import argparse
import collections
import datetime
import glob
import json
import math
import os
import re
import subprocess
import sys

DEFAULT_PROJECT_DIR = os.path.expanduser(
    "~/.claude/projects/C--Users-maddv-Projects-R2-AI")

# Sessions with fewer than this many tool calls are excluded from the
# per-session distribution, exactly as pass10.py did. They are NOT excluded
# from the pooled totals -- see the denominators note in the report.
MIN_CALLS = 20

# Only these tools execute anything, and they are derived from the corpus rather
# than guessed: Bash and PowerShell are the only shell-executing tools in it.
#
# THE FILTER IS NOT "EXEC TOOLS ONLY", and the first draft of it that was, was
# WRONG. `Edit: string not found` fires inside an EDIT tool result, so an
# exec-only filter deleted 30 of its 40 real firings while claiming to be
# removing noise. The rule that works is two-part:
#
#   - a tool result the harness itself marked is_error is the tool's OWN error,
#     whatever the tool -- always eligible;
#   - anything else is eligible only if it came out of a shell, because that is
#     where a trap shows up as output rather than as text being read.
#
# What that removes is exactly what section 3.3 objects to: a Read of CLAUDE.md,
# a Grep over the decision records, a Write echoing its own content back.
EXEC_TOOLS = ("Bash", "PowerShell")


class Sig(object):
    """One trap signature.

    pattern        -- compiled regex, already tightened to the ERROR SHAPE where
                      one exists (see `pwsh attempted`, which no longer matches
                      the bare word).
    needs_context  -- True when the pattern alone cannot tell a firing from a
                      quotation, so a non-zero exit or an error word must also
                      appear near the match.
    """

    def __init__(self, name, pattern, needs_context=False, note=""):
        self.name = name
        self.pattern = pattern
        self.needs_context = needs_context
        self.note = note


# --- the scoped signature set --------------------------------------------
#
# TWO OF pass10.py THIRTEEN SIGNATURES ARE NOT HERE.
#
# `PS && parse error` fired 0 times in 0 sessions across the whole corpus
# (TE-S0 fact F7; re-derived at 1 hit in 1 session once the corpus had grown a
# few more hours, which is still no base rate). A control that cannot detect a
# rise in itself is decoration. Decision 0023 is the precedent: a
# specified-but-powerless rule is DELETED rather than carried, because the harm
# is a session believing a control exists.
#
# `pwsh attempted` is dropped for the SAME reason, reached the other way round.
# pass10.py counted 128 hits in 58 sessions on the bare word `pwsh` -- which
# CLAUDE.md contains, so every session that read it scored. Scoped to the shape
# the interpreter actually produces when it is missing, the count is ZERO. It
# was then re-probed with a deliberately WIDER pattern (`pwsh` within 120
# characters of "not recognized", "command not found", "No such file",
# "cannot be loaded" or "is not the name", in either direction) to make a miss
# visible rather than assumed: also ZERO. In 28 days nobody ever ran pwsh. The
# 128 were 100% false positives, and this is the clearest evidence there is for
# why section 3.3 refused to let the audit script ship as a tool.

SIGNATURES = [
    Sig("grep -i abort (exit 134)",
        # TIGHTENED TWICE. The first draft matched 134 anywhere near the words
        # grep or abort and scored 25% precision on 20 hand-read hits: this
        # repository writes about the trap constantly, and that prose flows
        # through Bash whenever an evidence file is assembled or read back.
        # Only a MACHINE-EMITTED exit code counts now -- the tool own
        # "Exit code 134" footer, or a captured echo of $?. Prose forms
        # ("aborts with exit 134", "(exit 134)", "exits 134") do not match,
        # deliberately.
        # The third alternative was `134 Aborted` and it was WRONG, which the
        # recall check caught: bash reports the PID, not the signal, so the real
        # P8R-B firing reads "line 20:  2060 Aborted   grep -n -i -e cost ...".
        # The signature that names the trap could not see the one instance the
        # repository has written down about it.
        re.compile(r"(?m)^Exit code 134\b"
                   r"|\bexit(?:\s*code)?\s*[=:]\s*134\b"
                   r"|\b\d{2,}\s+Aborted\b", re.I),
        note="GNU grep 3.0 aborts with exit 134 on -i with two or more -e patterns, printing nothing"),

    Sig("NativeCommandError",
        # TIGHTENED. The bare token scored 55% on 20 hand-read hits: the other
        # nine were this repository own prose about the trap, a commit message,
        # and a test harness whose PASS line names it. PowerShell prints the
        # error as a FullyQualifiedErrorId, and that form cannot be written by
        # accident.
        re.compile(r"FullyQualifiedErrorId\s*:\s*NativeCommandError", re.I),
        note="PS 5.1 wraps a native command stderr in a terminating error under EAP=Stop"),

    Sig("pathspec did not match",
        re.compile(r"pathspec '[^']*' did not match", re.I),
        note="git's own error text"),

    Sig("Edit: string not found",
        # TIGHTENED. The bare "has not been read yet" also matches a string in
        # the product own UI (backend/app/ui/app.js tells the operator that a
        # registered list "has not been read yet, so ..."), so four of twenty
        # hand-read hits were sessions reading that file. Both alternatives are
        # now the tool full refusal sentence.
        re.compile(r"String to replace not found in file"
                   r"|has not been read yet\. Read it first", re.I),
        note="the Edit tool own refusal text, in full"),

    Sig("file not found",
        re.compile(r"no such file or directory", re.I),
        note="the OS error text, in either casing"),

    Sig("command not found / not recog",
        re.compile(r":\s*command not found"
                   r"|is not recognized as (?:an internal|the name of)"
                   r"|The term '[^']*' is not recognized", re.I),
        note="tightened from a bare substring to the shell's own error shape"),

    Sig("python traceback",
        re.compile(r"traceback \(most recent call last\)", re.I),
        note="Python's own error text"),

    Sig("SyntaxError",
        re.compile(r"\bSyntaxError:"),
        note="tightened to the colon form Python actually prints"),

    Sig("MSYS path rewrite",
        re.compile(r"C:[/\\]Program Files[/\\]Git[/\\](?!bin|usr|mingw|cmd|etc)", re.I),
        # NO error-context gate, deliberately, and the reason is measured. With
        # one, the P14-J installer firing -- the loudest recorded instance there
        # is, an Inno setup that ran interactively and installed nothing -- was
        # DROPPED, because the installer log line carries no error word and no
        # non-zero exit within the window. A rewrite is silent by nature: that
        # is the whole trap. Precision pays for it, and this signature is
        # INDICATIVE ONLY as a result. `etc` joins the excluded subdirectories
        # because C:/Program Files/Git/etc/gitconfig is a real path, not a
        # rewrite.
        note="MSYS rewrote a slash-led argument before the native binary saw it. "
             "INDICATIVE ONLY: this repository writes about the trap constantly and the "
             "prose is indistinguishable from the firing"),

    Sig("preflight Gate Failed",
        re.compile(r"^Gate Failed:", re.I | re.M),
        note="preflight.ps1's own failure line, anchored"),

    Sig("board -Check FAIL",
        # board.ps1 -Check own failure line, in its own shape. `^FAIL:` alone
        # also caught other programs FAIL: lines (a publish-tree check, in the
        # sample), and pass10.py `-Check.*FAIL` caught any prose about the gate
        # at all.
        re.compile(r"^FAIL: \d+ issue\(s\) found:", re.M),
        note="board.ps1 -Check own failure line, in its own shape"),
]

# pass10.py's ORIGINAL set, kept verbatim for --compat. Do not tighten these:
# their whole purpose is to reproduce the audit script's arithmetic so the
# promotion can be proven faithful before the scoping is judged.
LEGACY_SIGNATURES = [
    ("grep -i abort (exit 134)",      re.compile(r'\b134\b.*(grep|abort)|grep.*\b134\b', re.I)),
    ("PS && parse error",             re.compile(r"token '&&' is not a valid|&&' is not a valid statement separator", re.I)),
    ("NativeCommandError",            re.compile(r'NativeCommandError', re.I)),
    ("pathspec did not match",        re.compile(r"pathspec '.*' did not match", re.I)),
    ("Edit: string not found",        re.compile(r'string to replace not found|has not been read yet', re.I)),
    ("file not found",                re.compile(r'no such file or directory', re.I)),
    ("command not found / not recog", re.compile(r'command not found|is not recognized as', re.I)),
    ("python traceback",              re.compile(r'traceback \(most recent call last\)', re.I)),
    ("SyntaxError",                   re.compile(r'\bSyntaxError\b')),
    ("MSYS path rewrite",             re.compile(r'C:[/\\]Program Files[/\\]Git[/\\](?!bin|usr|mingw|cmd)', re.I)),
    ("pwsh attempted",                re.compile(r'\bpwsh\b')),
    ("preflight Gate Failed",         re.compile(r'Gate Failed:', re.I)),
    ("board -Check FAIL",             re.compile(r'^FAIL:|-Check.*FAIL', re.I | re.M)),
]

# HAND-MEASURED PRECISION, TE-S0 (exit criterion X5, DEPLOYMENT_AND_VERIFICATION.md
# section 3.3). `sampled` is the number of hits READ BY HAND; `true` is how many
# of them were real firings rather than the repository writing about the trap.
# Four signatures had fewer than 20 hits in the window, so ALL of them were read
# and `sampled` equals the total -- stronger than a sample, and said so.
#
# A signature below 0.50 is printed INDICATIVE ONLY and NEVER gates a stage.
#
# CHANGING A PATTERN INVALIDATES ITS ENTRY. Re-sample in the same edit; a
# precision figure carried across a pattern change is a number about a tool that
# no longer exists. The figures below were measured against a frozen snapshot of
# the transcript corpus (329 sessions, 519 MB, taken 2026-09-09), because the
# live corpus grows while the tool reads it.
PRECISION = {
    "grep -i abort (exit 134)":      {"sampled": 20, "true": 20, "precision": 1.00, "of": 33},
    "NativeCommandError":            {"sampled": 20, "true": 20, "precision": 1.00, "of": 28},
    "pathspec did not match":        {"sampled": 7,  "true": 4,  "precision": 0.57, "of": 7},
    "Edit: string not found":        {"sampled": 20, "true": 20, "precision": 1.00, "of": 30},
    "file not found":                {"sampled": 20, "true": 18, "precision": 0.90, "of": 415},
    "command not found / not recog": {"sampled": 20, "true": 19, "precision": 0.95, "of": 21},
    "python traceback":              {"sampled": 20, "true": 19, "precision": 0.95, "of": 332},
    "SyntaxError":                   {"sampled": 20, "true": 20, "precision": 1.00, "of": 59},
    "MSYS path rewrite":             {"sampled": 20, "true": 6,  "precision": 0.30, "of": 29},
    "preflight Gate Failed":         {"sampled": 15, "true": 15, "precision": 1.00, "of": 15},
    "board -Check FAIL":             {"sampled": 20, "true": 20, "precision": 1.00, "of": 42},
}

# HAND-MEASURED RECALL, TE-S0 (exit criterion X4). Each entry is a trap firing
# this repository has WRITTEN DOWN -- in the DEF-nn register or in the agent
# memory hubs -- searched for in the transcript of the session that suffered it.
# A signature that found NONE of its recorded instances would be dropped: it
# would demonstrably be unable to see the thing it names.
#
# Two misses were found and BOTH were pattern defects, fixed here rather than
# excused:
#   - grep-134 required "134 Aborted". Bash prints the PID, not the signal, so
#     the P8R-B firing reads "line 20:  2060 Aborted  grep -n -i -e cost ...".
#   - MSYS carried an error-context requirement, and the P14-J installer log
#     line carries no error word at all. A silent rewrite is the whole trap.
# `checked` counts only instances PINNED TO A NAMED SESSION, because only those
# can be searched for. Five signatures have no such instance: the register and
# the memory hubs name the trap without naming the session that suffered it, or
# -- for `file not found` -- the recorded entry (DEF-59) is a PRODUCT crash
# rather than a session-level firing, which is a different thing counted by a
# different denominator. Those rows read 0/0 and must not be read as a pass.
RECALL = {
    "grep -i abort (exit 134)":      {"checked": 2, "found": 2},
    "NativeCommandError":            {"checked": 2, "found": 2},
    "pathspec did not match":        {"checked": 1, "found": 1},
    "MSYS path rewrite":             {"checked": 2, "found": 2},
    "preflight Gate Failed":         {"checked": 1, "found": 1},
    "board -Check FAIL":             {"checked": 1, "found": 1},
    "file not found":                {"checked": 0, "found": 0},
    "command not found / not recog": {"checked": 0, "found": 0},
    "python traceback":              {"checked": 0, "found": 0},
    "SyntaxError":                   {"checked": 0, "found": 0},
    "Edit: string not found":        {"checked": 0, "found": 0},
}

NONZERO_EXIT_RE = re.compile(
    r"\bexit(?:\s*code)?\s*[=:]?\s*(?!0\b)\d+"
    r"|\bexited\s+(?!0\b)\d+"
    r"|\bExitCode\s*[:=]\s*(?!0\b)\d+", re.I)

ERROR_WORD_RE = re.compile(
    r"\b(?:fatal|error|errors|failed|failure|exception|traceback"
    r"|not recognized|command not found|no such file|denied|refused)\b", re.I)

CONTEXT_WINDOW = 300

# An assembled evidence transcript REPLAYS an older firing. This repository
# evidence files quote commands as prompt lines beginning with a dollar sign and
# fence sections with "--- begin ... ---", so a match sitting beside one of
# those is almost always a recorded failure being read back, not a failure
# happening now. It matters because a burn-in detector must track FAILURES, and
# an unsuppressed replay makes the rate track how much evidence a window
# happened to write.
REPLAY_RE = re.compile(r"(?m)^\s*\$ \S|^\s*---\s+(?:begin|end)\s", re.I)
REPLAY_WINDOW = 400


def in_error_context(is_error, text, start, end):
    """Is this match sitting in output that FAILED, rather than in prose?"""
    if is_error:
        return True
    window = text[max(0, start - CONTEXT_WINDOW):end + CONTEXT_WINDOW]
    if NONZERO_EXIT_RE.search(window):
        return True
    if ERROR_WORD_RE.search(window):
        return True
    return False


# --- statistics -----------------------------------------------------------

def poisson_cdf(k, mu):
    """P(X <= k) for X ~ Poisson(mu), summed in log space."""
    if mu <= 0:
        return 1.0
    total = 0.0
    for i in range(0, k + 1):
        total += math.exp(-mu + i * math.log(mu) - math.lgamma(i + 1))
    return total


def poisson_upper(k, conf=0.95):
    """Exact (Garwood) upper confidence limit on a Poisson mean given k events.

    The value mu for which P(X <= k; mu) equals (1-conf)/2. No scipy: bisection
    over the CDF above, which is monotone in mu.
    """
    alpha = (1.0 - conf) / 2.0
    if k == 0:
        return -math.log(alpha)
    lo = float(k)
    hi = float(k) + 10.0 * math.sqrt(k + 1.0) + 10.0
    while poisson_cdf(k, hi) > alpha:
        hi *= 2.0
        if hi > 1e12:
            return float("inf")
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if poisson_cdf(k, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def rate_per_100(count, calls):
    if calls <= 0:
        return 0.0
    return 100.0 * count / calls


# --- corpus ---------------------------------------------------------------

def result_text(block):
    content = block.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(part.get("text", "") for part in content
                         if isinstance(part, dict) and part.get("type") == "text")
    return json.dumps(content or "")


def parse_stamp(value):
    if not value:
        return None
    try:
        return datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


class SessionScan(object):
    def __init__(self, session_id, started):
        self.session_id = session_id
        self.started = started
        self.calls = 0
        self.errors = 0
        self.retries = 0
        self.sig_hits = collections.Counter()
        self.hits = []          # (signature, excerpt) for sampling


def scan_session(path, sigs, scoped):
    """Walk one transcript. `scoped` selects the exec-tool + error-context rules."""
    session_id = os.path.splitext(os.path.basename(path))[0]
    started = None
    id2name = {}
    scan = SessionScan(session_id, None)
    last_error_tool = None
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if started is None:
            started = parse_stamp(record.get("timestamp"))
        message = record.get("message")
        if not isinstance(message, dict):
            continue
        content = message.get("content")
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                id2name[block.get("id")] = block.get("name")
                scan.calls += 1
                if last_error_tool and block.get("name") == last_error_tool:
                    scan.retries += 1
                last_error_tool = None
            elif block.get("type") == "tool_result":
                text = result_text(block)
                is_error = bool(block.get("is_error"))
                tool = id2name.get(block.get("tool_use_id"))
                if is_error:
                    scan.errors += 1
                    last_error_tool = tool
                if scoped and not is_error and tool not in EXEC_TOOLS:
                    continue
                for sig in sigs:
                    name = sig.name if isinstance(sig, Sig) else sig[0]
                    pattern = sig.pattern if isinstance(sig, Sig) else sig[1]
                    match = pattern.search(text)
                    if not match:
                        continue
                    if scoped and sig.needs_context:
                        if not in_error_context(is_error, text, match.start(), match.end()):
                            continue
                    if scoped and not is_error:
                        replay = text[max(0, match.start() - REPLAY_WINDOW):
                                      match.end() + REPLAY_WINDOW]
                        if REPLAY_RE.search(replay):
                            continue
                    scan.sig_hits[name] += 1
                    lo = max(0, match.start() - 120)
                    hi = min(len(text), match.end() + 120)
                    excerpt = text[lo:hi].replace("\n", " | ")
                    scan.hits.append((name, is_error, tool, excerpt))
    scan.started = started
    return scan


def collect(project_dir, since, until, sigs, scoped):
    paths = sorted(glob.glob(os.path.join(project_dir, "*.jsonl")))
    scans = []
    skipped_no_stamp = 0
    for path in paths:
        scan = scan_session(path, sigs, scoped)
        if since or until:
            if scan.started is None:
                skipped_no_stamp += 1
                continue
            if since and scan.started < since:
                continue
            if until and scan.started > until:
                continue
        scans.append(scan)
    return scans, skipped_no_stamp


# --- the block denominator ------------------------------------------------

def git(args, cwd):
    # encoding is EXPLICIT. subprocess's text=True decodes with the locale
    # codec, which is cp1252 on this machine, and PROGRESS.md is UTF-8 -- so
    # text=True raises UnicodeDecodeError on a byte it cannot map and the whole
    # denominator disappears behind a traceback. Measured here, not assumed.
    proc = subprocess.run(["git"] + args, cwd=cwd, capture_output=True,
                          encoding="utf-8", errors="replace")
    return proc.returncode, (proc.stdout or ""), (proc.stderr or "")


def done_rows_at(ref, repo_root):
    code, out, err = git(["show", "%s:PROGRESS.md" % ref], repo_root)
    if code != 0:
        return None, "git show %s:PROGRESS.md exited %d: %s" % (ref, code, err.strip())
    if not out:
        return None, "git show %s:PROGRESS.md exited 0 but returned nothing" % ref
    return sum(1 for line in out.splitlines() if line.startswith("- [x]")), None


def block_denominator(repo_root, window_start, window_end):
    """Blocks closed in the window, by 0166 C1's method: count `- [x]` rows in
    PROGRESS.md at the last commit before the window opened, and again at the
    last commit before it closed. Never fabricated -- if git cannot answer, the
    report says UNAVAILABLE and why."""
    if window_start is None:
        return None, "no window start (the corpus carried no usable timestamp)"
    args_start = ["rev-list", "-1", "--before=%s" % window_start.isoformat(), "HEAD"]
    code, out, err = git(args_start, repo_root)
    if code != 0 or not out.strip():
        return None, "git rev-list found no commit before %s (%s)" % (window_start.isoformat(), err.strip())
    base = out.strip()
    substitution = None
    probe, probe_err = done_rows_at(base, repo_root)
    if probe is None and "exists on disk, but not in" in (probe_err or ""):
        # The window opened BEFORE PROGRESS.md existed. That is a real state --
        # the corpus's first session predates the board by a few hours -- and
        # the honest answer is to move the base to the commit that INTRODUCED
        # the board and say so, not to report a count taken from nothing.
        code2, out2, err2 = git(["log", "--diff-filter=A", "--format=%H", "--", "PROGRESS.md"], repo_root)
        intro = [x for x in (out2 or "").split() if x]
        if not intro:
            return None, "PROGRESS.md does not exist at %s and its introducing commit could not be found" % base[:7]
        substitution = ("PROGRESS.md did not exist at %s (the last commit before the window opened); "
                        "base moved to %s, the commit that introduced it" % (base[:7], intro[-1][:7]))
        base = intro[-1]
    end_ref = "HEAD"
    if window_end is not None:
        code, out2, err2 = git(["rev-list", "-1", "--before=%s" % window_end.isoformat(), "HEAD"], repo_root)
        if code == 0 and out2.strip():
            end_ref = out2.strip()
    before, err1 = done_rows_at(base, repo_root)
    after, err2 = done_rows_at(end_ref, repo_root)
    if before is None:
        return None, err1
    if after is None:
        return None, err2
    return {
        "base": base[:7], "base_done": before,
        "head": end_ref[:7] if end_ref != "HEAD" else "HEAD",
        "head_done": after, "blocks": after - before,
        "substitution": substitution,
        "method": "git rev-list -1 --before=<window edge> HEAD (the NEWEST commit before "
                  "that edge, not the introducing one), then git show <sha>:PROGRESS.md "
                  "counting lines that start '- [x]' (0166 C1's method)",
    }, None


# --- report ---------------------------------------------------------------

def render(scans, skipped_no_stamp, sigs, scoped, blocks, blocks_err, args):
    out = []
    def line(text=""):
        out.append(text)

    measured = [s for s in scans if s.calls >= MIN_CALLS]
    all_calls = sum(s.calls for s in scans)
    measured_calls = sum(s.calls for s in measured)
    all_errors = sum(s.errors for s in scans)
    all_retries = sum(s.retries for s in scans)

    window = "all sessions in the project directory"
    if args.since or args.until:
        window = "%s .. %s" % (args.since or "(start)", args.until or "(now)")

    line("=" * 84)
    line("QUALITY SIGNALS  (%s)" % window)
    line("=" * 84)
    line("  mode              : %s" % ("COMPAT (pass10.py patterns, no scoping)" if not scoped else "scoped (exec tools + error context)"))
    line("  sessions total    : %d" % len(scans))
    line("  sessions measured : %d   (>= %d tool calls)" % (len(measured), MIN_CALLS))
    if skipped_no_stamp:
        line("  sessions skipped  : %d   (no usable timestamp; a window was requested)" % skipped_no_stamp)
    line("  tool calls        : %s   (all sessions)" % f"{all_calls:,}")
    line("  tool calls        : %s   (measured sessions only)" % f"{measured_calls:,}")
    line("  hard errors       : %s (%.2f per 100 calls)" % (f"{all_errors:,}", rate_per_100(all_errors, all_calls)))
    line("  retry-after-error : %s (%.2f per 100 calls)" % (f"{all_retries:,}", rate_per_100(all_retries, all_calls)))
    line()
    line("  BOTH DENOMINATORS (0166 decision 11). Section 2.1 of the deployment document")
    line("  proves its power in SESSIONS; section 5 spends it in BLOCKS. They are not the")
    line("  same unit and nothing in either document reconciles them.")
    if blocks:
        line("    blocks closed in this window : %d" % blocks["blocks"])
        line("      %s done rows at %s -> %s at %s" % (blocks["base_done"], blocks["base"], blocks["head_done"], blocks["head"]))
        line("      method: %s" % blocks["method"])
        if blocks.get("substitution"):
            line("      NOTE: %s" % blocks["substitution"])
        if blocks["blocks"] > 0:
            line("    sessions per block            : %.2f  (%d measured sessions / %d blocks)"
                 % (len(measured) / float(blocks["blocks"]), len(measured), blocks["blocks"]))
            line("    tool calls per block          : %.1f" % (all_calls / float(blocks["blocks"])))
    else:
        line("    blocks closed in this window : UNAVAILABLE -- %s" % blocks_err)
        line("    Not estimated. A denominator nobody can reproduce is worse than a missing one.")
    line()

    # per-session distribution, as pass10.py printed it
    if measured:
        import statistics
        for label, attr in (("hard errors / 100 calls", "errors"), ("retries / 100 calls", "retries")):
            values = sorted(rate_per_100(getattr(s, attr), s.calls) for s in measured)
            n = len(values)
            mean = statistics.mean(values)
            sd = statistics.pstdev(values)
            line("  %-24s mean %5.2f  sd %5.2f  median %5.2f  p90 %5.2f  max %6.2f"
                 % (label, mean, sd, values[n // 2], values[int(n * 0.9)], values[-1]))
            line("  %-24s => a regression threshold at mean+2sd = %.2f" % ("", mean + 2 * sd))
        line()

    line("=" * 84)
    line("TRAP SIGNATURES -- count, pooled rate, and the Poisson bound above it")
    line("=" * 84)
    line("  A rate ABOVE its own upper bound in a later window is the signal. The bound is")
    line("  the exact (Garwood) 95% upper limit on this window's count, expressed per 100")
    line("  tool calls, so it already carries this window's sample size.")
    line()
    line("  %-34s %6s %8s %9s %9s  %s" % ("signature", "hits", "sessions", "per100", "bound", "verdict"))
    names = [s.name if isinstance(s, Sig) else s[0] for s in sigs]
    for name in names:
        hits = sum(s.sig_hits.get(name, 0) for s in scans)
        sessions = sum(1 for s in scans if s.sig_hits.get(name, 0) > 0)
        rate = rate_per_100(hits, all_calls)
        bound = rate_per_100(poisson_upper(hits), all_calls)
        if hits == 0:
            verdict = "NO BASE RATE - cannot detect a rise"
        elif hits < 30:
            verdict = "weak (rare)"
        else:
            verdict = "usable"
        prec = PRECISION.get(name)
        rec = RECALL.get(name)
        if prec is not None and prec["precision"] < 0.50:
            verdict = "INDICATIVE ONLY - never gates (precision %.0f%% of %d read by hand)" % (
                100.0 * prec["precision"], prec["sampled"])
        elif prec is not None:
            verdict += "  [precision %.0f%% of %d]" % (
                100.0 * prec["precision"], prec["sampled"])
        if rec is not None and rec["checked"] > 0:
            verdict += " [recall %d/%d recorded]" % (rec["found"], rec["checked"])
        elif rec is not None:
            verdict += " [recall unpinned: no record names the session that suffered it]"
        line("  %-34s %6d %8d %9.3f %9.3f  %s" % (name, hits, sessions, rate, bound, verdict))
    if scoped and len(PRECISION) < len(names):
        line()
        line("  PRECISION IS UNMEASURED in this build: the PRECISION table is empty, so no")
        line("  signature above carries a hand-sampled figure. Until it does, section 3.3's")
        line("  50% rule cannot be applied and no signature here may gate a stage.")
    line()
    return "\n".join(out)


# --- subcommands ----------------------------------------------------------

def cmd_scan(args):
    sigs = SIGNATURES if not args.compat else LEGACY_SIGNATURES
    scoped = not args.compat
    since = parse_stamp(args.since + "T00:00:00Z") if args.since else None
    until = parse_stamp(args.until + "T23:59:59Z") if args.until else None
    scans, skipped = collect(args.project_dir, since, until, sigs, scoped)
    if not scans:
        print("no sessions matched the window")
        return 1
    window_start = min([s.started for s in scans if s.started] or [None])
    window_end = max([s.started for s in scans if s.started] or [None])
    blocks, blocks_err = block_denominator(args.repo_root, since or window_start, until)
    print(render(scans, skipped, sigs, scoped, blocks, blocks_err, args))
    return 0


def cmd_sample(args):
    """Dump hits for a signature so precision can be read BY HAND (section 3.3).

    Deterministic stride sampling, not a random draw: the same corpus and the
    same -n give the same sample, so a second reader can check the first one's
    verdict against the same 20 excerpts.
    """
    sigs = SIGNATURES if not args.compat else LEGACY_SIGNATURES
    scoped = not args.compat
    since = parse_stamp(args.since + "T00:00:00Z") if args.since else None
    until = parse_stamp(args.until + "T23:59:59Z") if args.until else None
    scans, _ = collect(args.project_dir, since, until, sigs, scoped)
    pool = []
    for scan in scans:
        for name, is_error, tool, excerpt in scan.hits:
            if name == args.signature:
                pool.append((scan.session_id[:8], is_error, tool, excerpt))
    if not pool:
        print("no hits for signature %r" % args.signature)
        return 1
    stride = max(1, len(pool) // args.n)
    chosen = pool[::stride][:args.n]
    print("signature : %s" % args.signature)
    print("total hits: %d" % len(pool))
    print("sampled   : %d  (every %d-th hit, deterministic)" % (len(chosen), stride))
    print("=" * 84)
    for i, (sid, is_error, tool, excerpt) in enumerate(chosen, 1):
        print("[%02d] session=%s tool=%s is_error=%s" % (i, sid, tool, is_error))
        print("     %s" % excerpt[:300])
    return 0


def cmd_hits(args):
    """Every hit for a signature, with its session and date -- the input to a
    RECALL check against the DEF-nn register and the memory hubs."""
    sigs = SIGNATURES if not args.compat else LEGACY_SIGNATURES
    scoped = not args.compat
    scans, _ = collect(args.project_dir, None, None, sigs, scoped)
    rows = []
    for scan in scans:
        n = scan.sig_hits.get(args.signature, 0)
        if n:
            stamp = scan.started.isoformat() if scan.started else "(no timestamp)"
            rows.append((stamp, scan.session_id[:8], n))
    rows.sort()
    print("signature: %s" % args.signature)
    print("sessions with at least one hit: %d   total hits: %d"
          % (len(rows), sum(r[2] for r in rows)))
    for stamp, sid, n in rows:
        print("  %s  %s  hits=%d" % (stamp, sid, n))
    return 0


def cmd_self_test(args):
    """The only proof there is: preflight runs no gate over scripts/tools/."""
    failures = []

    def check(label, condition):
        if not condition:
            failures.append(label)

    # The Poisson bound must bracket the count and grow with confidence.
    check("poisson_upper(0) is about 3.69", abs(poisson_upper(0) - 3.689) < 0.01)
    check("poisson_upper(10) > 10", poisson_upper(10) > 10)
    check("poisson_upper(100) > 100", poisson_upper(100) > 100)
    check("poisson_upper(100) < 130", poisson_upper(100) < 130)
    check("bound is monotone", poisson_upper(50) < poisson_upper(51))

    # `pwsh attempted` is DROPPED, and the reason is pinned rather than
    # described: pass10.py fires on a CLAUDE.md mention, which is the exact
    # defect section 3.3 names.
    check("pwsh attempted is dropped from the shipped set",
          "pwsh attempted" not in [s.name for s in SIGNATURES])
    legacy_pwsh = [p for n, p in LEGACY_SIGNATURES if n == "pwsh attempted"][0]
    check("legacy pwsh DOES fire on a bare mention (the defect being fixed)",
          bool(legacy_pwsh.search("`pwsh` is NOT installed.")))

    # board -Check FAIL must match the board own line shape, not any FAIL:.
    board = [s for s in SIGNATURES if s.name == "board -Check FAIL"][0]
    check("board FAIL: prose about -Check does not fire",
          not board.pattern.search("run board.ps1 -Check and it should not FAIL"))
    check("board FAIL: another program FAIL: line does not fire",
          not board.pattern.search("FAIL: publish tree not found at C:\\tmp\\x"))
    check("board FAIL: the real line fires",
          bool(board.pattern.search("PASS: 2 rows\nFAIL: 1 issue(s) found:")))

    # grep-134 must need a MACHINE-EMITTED exit code, not prose about the trap.
    g134 = [s for s in SIGNATURES if s.name == "grep -i abort (exit 134)"][0]
    check("grep134: CLAUDE.md prose does not fire",
          not g134.pattern.search("GNU grep 3.0 in this Git-Bash ABORTS with exit 134 on -i"))
    check("grep134: a report row does not fire",
          not g134.pattern.search("  grep -i abort (exit 134)   95   62  yes"))
    check("grep134: the tool exit footer fires",
          bool(g134.pattern.search("Exit code 134\n--- repeat of the earlier false-empty ---")))
    check("grep134: a captured exit=134 fires",
          bool(g134.pattern.search("docs/decisions/0087-*.md\nexit=134\n=== headings ===")))

    # grep-134 must see bash job-control report, where the number is a PID.
    check("grep134: the bash Aborted line fires (PID, not 134)",
          bool(g134.pattern.search(
              "assemble-p8rb.sh: line 20:  2060 Aborted    grep -n -i -e cost -e price")))

    # MSYS must see a silent rewrite with no error word anywhere near it.
    msys = [s for s in SIGNATURES if s.name == "MSYS path rewrite"][0]
    check("MSYS: the installer switch rewrite fires",
          bool(msys.pattern.search('"C:/Program Files/Git/VERYSILENT" "C:/Program Files/Git/NORESTART"')))
    check("MSYS: a real Git subdirectory does not fire",
          not msys.pattern.search("file:C:/Program Files/Git/etc/gitconfig\ttrue"))
    check("MSYS: it carries no error-context requirement",
          msys.needs_context is False)

    # NativeCommandError must need the FullyQualifiedErrorId form.
    nce = [s for s in SIGNATURES if s.name == "NativeCommandError"][0]
    check("NCE: prose about the trap does not fire",
          not nce.pattern.search("wraps it in a terminating NativeCommandError even on a clean run"))
    check("NCE: the printed error fires",
          bool(nce.pattern.search("    + FullyQualifiedErrorId : NativeCommandError")))

    # Replay suppression.
    check("replay: an assembled transcript prompt line is a replay",
          bool(REPLAY_RE.search("$ powershell.exe -File ./scripts/board.ps1 -Check")))
    check("replay: a begin fence is a replay",
          bool(REPLAY_RE.search("  --- begin seven-case flip pin transcript ---")))
    check("replay: ordinary shell output is not",
          not REPLAY_RE.search("total 32\ndrwxr-xr-x 1 maddv 197609 0 Aug 22 09:40 fixtures"))

    # SyntaxError must need the colon Python prints.
    syn = [s for s in SIGNATURES if s.name == "SyntaxError"][0]
    check("SyntaxError: the word alone does not fire",
          not syn.pattern.search("this would be a SyntaxError in 3.11"))
    check("SyntaxError: the printed form fires",
          bool(syn.pattern.search("  SyntaxError: invalid syntax")))

    # Edit refusal must not match the product own UI string.
    edit = [s for s in SIGNATURES if s.name == "Edit: string not found"][0]
    check("Edit: the app.js UI sentence does not fire",
          not edit.pattern.search(
              "Nothing has been sent. The registered list has not been read yet, so nothing"))
    check("Edit: the tool refusal fires",
          bool(edit.pattern.search("<tool_use_error>String to replace not found in file.")))
    check("Edit: the read-first refusal fires",
          bool(edit.pattern.search("File has not been read yet. Read it first before writing to it.")))

    # The error-context gate.
    check("context: an is_error result is an error context",
          in_error_context(True, "anything", 0, 3))
    check("context: exit=0 nearby is NOT an error context",
          not in_error_context(False, "ran fine, exit=0, all quiet, nothing to see", 9, 12))
    check("context: a non-zero exit nearby IS",
          in_error_context(False, "boom exit=134 and nothing printed", 5, 9))

    # && must be gone from the shipped set and present in the legacy one.
    check("&& signature dropped from the shipped set",
          "PS && parse error" not in [s.name for s in SIGNATURES])
    check("&& signature kept in the legacy set for --compat",
          "PS && parse error" in [n for n, _ in LEGACY_SIGNATURES])

    # Both hand-measured tables must name live signatures, and must COVER every
    # one of them: a signature with no precision figure is a signature nobody
    # read, and section 3.3 does not let one of those gate a stage.
    live = [s.name for s in SIGNATURES]
    for name in PRECISION:
        check("PRECISION names a live signature: %s" % name, name in live)
    for name in RECALL:
        check("RECALL names a live signature: %s" % name, name in live)
    for name in live:
        check("every live signature has a precision figure: %s" % name,
              name in PRECISION)
        check("every live signature has a recall entry: %s" % name,
              name in RECALL)
    for name, row in PRECISION.items():
        check("precision arithmetic holds for %s" % name,
              abs(row["true"] / float(row["sampled"]) - row["precision"]) < 0.01)
        check("precision sample does not exceed the hit count for %s" % name,
              row["sampled"] <= row["of"])

    for f in failures:
        print("FAIL: %s" % f)
    print("self-test: %d check(s) failed" % len(failures))
    return 1 if failures else 0


def main(argv):
    # Python decodes AND ENCODES with the locale codec when its stdout is
    # redirected, which is cp1252 here. A transcript excerpt containing a BOM,
    # an em-dash or a box-drawing character then kills the run with
    # UnicodeEncodeError halfway down a sample -- measured, mid-sample, at hit
    # 18 of 20. Nothing this tool prints is worth losing a run over, so the
    # stream is reconfigured and unmappable characters are replaced.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(description="R2-AI burn-in detector")
    parser.add_argument("--project-dir", default=DEFAULT_PROJECT_DIR)
    parser.add_argument("--repo-root", default=os.getcwd())
    sub = parser.add_subparsers(dest="command")

    def add_window(p):
        p.add_argument("--since", help="YYYY-MM-DD; sessions starting on or after this date")
        p.add_argument("--until", help="YYYY-MM-DD; sessions starting on or before this date")
        p.add_argument("--compat", action="store_true",
                       help="reproduce pass10.py exactly: its patterns, no exec-tool filter, "
                            "no error-context gate")

    p_scan = sub.add_parser("scan", help="the window's table (default)")
    add_window(p_scan)
    p_scan.set_defaults(func=cmd_scan)

    p_sample = sub.add_parser("sample", help="dump hits for hand-measured precision")
    p_sample.add_argument("signature")
    p_sample.add_argument("-n", type=int, default=20)
    add_window(p_sample)
    p_sample.set_defaults(func=cmd_sample)

    p_hits = sub.add_parser("hits", help="every hit with session and date, for recall")
    p_hits.add_argument("signature")
    add_window(p_hits)
    p_hits.set_defaults(func=cmd_hits)

    p_self = sub.add_parser("self-test")
    p_self.set_defaults(func=cmd_self_test)

    args = parser.parse_args(argv)
    if not args.command:
        args = parser.parse_args(["scan"] + argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
