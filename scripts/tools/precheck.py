"""precheck.py -- L2: re-run a v2 brief's facts, and report what has drifted.

Decision 0080 decision 2's L2: "every facts[].rederive command re-run at session
open; drift reported; load-bearing drift halts. Section 1.4's confirm-first-hand
rule becomes a check." It is the unlock decision 3 depends on -- nothing runs
unattended until a session can prove its own preconditions still hold.

  precheck.py <brief>   Run every facts[].rederive, print each beside its claim,
                        and compare it against the same command run at that
                        fact's own `at` commit. Exit codes below.
  precheck.py self-test The tool's own checks. preflight.ps1 runs no gate over
                        scripts/tools/ (P12-B F2), so this is the only proof
                        there is, and it runs by hand.

HOW DRIFT IS MEASURED, and why it is measured this way. A fact records a prose
claim, an `at` SHA and a `rederive` command. It records NO expected output, and
0080 decision 2's field set is closed -- brief_check.py treats an unknown
top-level key as a violation -- so adding an `expect:` field would amend a frozen
record and needs its own. Instead, for each distinct `at`, this tool materialises
that commit in a throwaway `git worktree`, runs the fact's command there, and
compares it to the same command run in the live tree. Same output AND same exit
code means OK; anything else means DRIFT.

THREE LIMITS, stated here because a reader who does not know them will over-read
an OK:

  1. Nothing marks a fact load-bearing, so EVERY drift is treated as load-bearing
     and any DRIFT exits non-zero. A false halt costs a gate question; a false
     pass costs a block built on a stale fact.
  2. A rederive that reads state outside the working tree -- `git ls-remote`, an
     HTTP probe, `command -v bash` -- gets the same answer in both runs for
     reasons that have nothing to do with the tree. OK there means "did not
     change", never "was verified".
  3. A gitignored artifact in the live tree looks exactly like drift, because to
     the worktree it is absent. That difference is REPORTED, not filtered:
     silently skipping ignored paths would hide a real change just as effectively
     as it hides a false one. Write a rederive that tests its claim, not a
     superset that happens to contain it.

Exit codes:
  0  every fact checked and unchanged
  1  at least one DRIFT (or TIMEOUT) -- halt under run-block SKILL.md section 7,
     or record a reasoned exception in this block's evidence
  2  the brief was refused: unreadable, invalid, or caught by brief_check.py's
     E4 escape guard
  3  no drift, but at least one fact could not be baselined at all -- checked
     nothing, so it is not a pass
"""

import os
import shutil
import subprocess
import sys
import tempfile

# scripts/tools/ has no __init__.py, so it is not a package and a sibling import
# needs an explicit sys.path entry (P12-B F5). brief_check is the only name below
# that is not Python 3.11 standard library, and it is a sibling module this block
# extends rather than a dependency -- 0080 decision 2's pure-stdlib constraint is
# about dependencies and stands.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from brief_check import BriefError, parse_front_matter, validate_doc

TIMEOUT_SECONDS = 120
MAX_SHOWN_LINES = 40

OK = "OK"
DRIFT = "DRIFT"
UNAVAILABLE = "BASELINE-UNAVAILABLE"
TIMEOUT = "TIMEOUT"
VERDICTS = (OK, DRIFT, UNAVAILABLE, TIMEOUT)

EXIT_OK = 0
EXIT_DRIFT = 1
EXIT_REFUSED = 2
EXIT_UNVERIFIED = 3

LIMIT_NOTE = (
    "  LIMIT: a rederive that reads state outside the working tree (git ls-remote, an\n"
    "         HTTP probe, command -v) answers the same in both runs for reasons that\n"
    "         have nothing to do with the tree. OK there means 'did not change', not\n"
    "         'was verified'. Each block's evidence states this for its own facts.")


# --- running a command ----------------------------------------------------

class Run(object):
    """One command's result: merged stdout+stderr, and the exit code SEPARATELY.

    Separately is the whole point. In this repository "zero matches, exit 1,
    empty stdout" is the passing shape of half the absence proofs, and GNU grep
    3.0 in this Git-Bash aborts with 134 printing nothing -- byte-identical
    output, completely different meaning. A bare `cmd | head` reports head's
    status and hides both.
    """

    __slots__ = ("output", "code", "timed_out")

    def __init__(self, output, code, timed_out=False):
        self.output = output
        self.code = code
        self.timed_out = timed_out

    def same_as(self, other):
        return self.code == other.code and self.output == other.output

    def lines(self):
        out = self.output.split("\n")
        if out and out[-1] == "":
            out.pop()
        return out


def normalize(text):
    """CRLF -> LF.

    Both runs are working-tree checkouts under core.autocrlf=true, so they agree
    on line endings already; this normalises the transport, not the content. A
    rederive that genuinely means to check line endings counts bytes (od, wc -c)
    and produces different TEXT either way -- see CLAUDE.md on why counting bytes
    is the only honest line-ending check.
    """
    return text.replace("\r\n", "\n").replace("\r", "\n")


def find_bash():
    found = shutil.which("bash")
    if found is None:
        raise BriefError(
            "bash is not on PATH, and facts[].rederive values are POSIX shell. Refusing "
            "to run them another way: PowerShell 5.1 does not escape embedded double "
            "quotes for CommandLineToArgvW, so a pattern like grep -n \"split ','\" "
            "reaches the program as a different string and comes back a silent "
            "false-empty -- indistinguishable from 'found nothing'.")
    return found


def run_bash(bash, command, cwd):
    try:
        proc = subprocess.run([bash, "-c", command], cwd=cwd, capture_output=True,
                              text=True, timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired as expired:
        partial = normalize(_as_text(expired.stdout)) + normalize(_as_text(expired.stderr))
        return Run(partial, None, True)
    return Run(normalize(proc.stdout) + normalize(proc.stderr), proc.returncode)


def _as_text(value):
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", "replace")
    return value


# --- verdicts -------------------------------------------------------------

def classify(live, base):
    if live.timed_out or (base is not None and base.timed_out):
        return TIMEOUT
    if base is None:
        return UNAVAILABLE
    return OK if live.same_as(base) else DRIFT


def verdict_exit(verdicts):
    if any(v in (DRIFT, TIMEOUT) for v in verdicts):
        return EXIT_DRIFT
    if any(v == UNAVAILABLE for v in verdicts):
        return EXIT_UNVERIFIED
    return EXIT_OK


# --- baselines ------------------------------------------------------------

def repo_root():
    proc = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise BriefError("git rev-parse --show-toplevel exited %d: %s"
                         % (proc.returncode, proc.stderr.strip()))
    return proc.stdout.strip()


class Baselines(object):
    """One throwaway detached worktree per distinct `at`, all removed in cleanup().

    Read-only by contract: nothing is ever committed from them, and cleanup()
    runs from a finally block so an exception mid-run still tidies up.
    """

    def __init__(self, root):
        self.root = root
        self.parent = None
        self.paths = {}
        self.errors = {}

    def path_for(self, sha):
        if sha in self.paths:
            return self.paths[sha]
        if self.parent is None:
            self.parent = tempfile.mkdtemp(prefix="precheck-worktrees-")
        target = os.path.join(self.parent, "at-" + sha)
        proc = subprocess.run(["git", "worktree", "add", "--detach", target, sha],
                              cwd=self.root, capture_output=True, text=True)
        if proc.returncode == 0:
            self.paths[sha] = target
        else:
            self.paths[sha] = None
            detail = normalize(proc.stderr).strip() or normalize(proc.stdout).strip()
            self.errors[sha] = detail.splitlines()[-1] if detail else (
                "git worktree add exited %d and said nothing" % proc.returncode)
        return self.paths[sha]

    def cleanup(self):
        for target in self.paths.values():
            if not target:
                continue
            subprocess.run(["git", "worktree", "remove", "--force", target],
                           cwd=self.root, capture_output=True, text=True)
            if os.path.isdir(target):
                shutil.rmtree(target, ignore_errors=True)
        if self.paths:
            subprocess.run(["git", "worktree", "prune"], cwd=self.root,
                           capture_output=True, text=True)
        if self.parent and os.path.isdir(self.parent):
            shutil.rmtree(self.parent, ignore_errors=True)
        self.parent = None


# --- rendering ------------------------------------------------------------

def render(label, run, note=None):
    """One captured run. The FIRST output line sits on the label line on purpose.

    It keeps the answer within three lines of the fact id, so `precheck.py <brief>
    | grep -A3 <id>` shows the id, the claim, the command and the answer -- which
    is how P12-B's E3 reads a single fact out of a full run.
    """
    if run is None:
        return ["  %-6s (no baseline) -- %s" % (label + ":", note or "unavailable")]
    code = "exit=timeout after %ds" % TIMEOUT_SECONDS if run.timed_out else "exit=%d" % run.code
    body = run.lines()
    head = body[0] if body else "(no output)"
    out = ["  %-6s %s, %d line(s)  |  %s" % (label + ":", code, len(body), head)]
    for extra in body[1:MAX_SHOWN_LINES]:
        out.append("         |  %s" % extra)
    if len(body) > MAX_SHOWN_LINES:
        out.append("         |  ... %d further line(s) not shown. The comparison used ALL "
                   "of them; only this display is capped." % (len(body) - MAX_SHOWN_LINES))
    return out


# --- subcommands ----------------------------------------------------------

def report(path, doc, bash, root):
    facts = doc["facts"]
    print("precheck %s" % path)
    print("  block=%s lane=%s autonomy=%s model=%s facts=%d"
          % (doc["block"], doc["lane"], doc["autonomy"], doc["model"], len(facts)))
    print("  shell:    %s" % bash)
    print("  live:     %s" % root)
    print("  baseline: one throwaway `git worktree add --detach` per distinct facts[].at")
    if not facts:
        print("  NOTE: this brief declares facts: [] -- 0 facts. This run asserts NOTHING "
              "about the brief's preconditions.")
        print("precheck: OK -- 0 fact(s) checked, and 0 checked is not 0 wrong")
        return EXIT_OK

    baselines = Baselines(root)
    verdicts = []
    try:
        for fact in facts:
            sha = fact["at"]
            live = run_bash(bash, fact["rederive"], root)
            worktree = baselines.path_for(sha)
            base = run_bash(bash, fact["rederive"], worktree) if worktree else None
            verdict = classify(live, base)
            verdicts.append(verdict)
            print("")
            print("%s  %s  at=%s" % (fact["id"], verdict, sha))
            print("  claim: %s" % fact["claim"])
            print("  cmd:   %s" % fact["rederive"])
            for line in render("live", live):
                print(line)
            for line in render("base", base, baselines.errors.get(sha)):
                print(line)
    finally:
        baselines.cleanup()

    print("")
    tally = ", ".join("%d %s" % (verdicts.count(v), v) for v in VERDICTS)
    status = {EXIT_OK: OK, EXIT_DRIFT: DRIFT, EXIT_UNVERIFIED: UNAVAILABLE}[verdict_exit(verdicts)]
    print("precheck: %s -- %d fact(s): %s" % (status, len(verdicts), tally))
    if DRIFT in verdicts or TIMEOUT in verdicts:
        print("  Nothing in 0080 decision 2's closed field set marks a fact load-bearing, so"
              "\n  EVERY drift is treated as load-bearing. Halt under run-block SKILL.md"
              "\n  section 7, or record a reasoned exception in this block's evidence.")
    if UNAVAILABLE in verdicts:
        print("  A fact with no baseline was CHECKED AGAINST NOTHING. That is not a pass, and"
              "\n  it is why this exits 3 rather than 0.")
    print(LIMIT_NOTE)
    return verdict_exit(verdicts)


def cmd_check(argv):
    if len(argv) != 1:
        return usage("<brief>")
    path = argv[0]
    try:
        bash = find_bash()
        root = repo_root()
        doc = parse_front_matter(path)
    except BriefError as err:
        print("precheck: REFUSED %s -- %s" % (path, err))
        return EXIT_REFUSED
    problems = validate_doc(doc)
    if problems:
        print("precheck: REFUSED %s -- %s" % (path, problems[0]))
        if len(problems) > 1:
            print("  (%d further violation(s); run brief_check.py validate for them)"
                  % (len(problems) - 1))
        return EXIT_REFUSED
    return report(path, doc, bash, root)


def _fixture(name):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", name)


def cmd_self_test(argv):
    if argv:
        return usage("self-test")
    import contextlib
    import io

    results = []

    def check(name, condition, detail=""):
        results.append((name, bool(condition), detail))

    def quietly(fn, *args):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = fn(*args)
        return code, buffer.getvalue()

    # -- classify: the pure core, exercised without touching git ---------------
    check("classify: identical output and exit code is OK",
          classify(Run("a\n", 0), Run("a\n", 0)) == OK)
    check("classify: different output is DRIFT",
          classify(Run("a\n", 0), Run("b\n", 0)) == DRIFT)
    check("classify: same output, different exit code is DRIFT",
          classify(Run("", 1), Run("", 0)) == DRIFT,
          "the absence-proof shape: empty stdout either way, verdict from the code alone")
    check("classify: a missing baseline is BASELINE-UNAVAILABLE",
          classify(Run("a\n", 0), None) == UNAVAILABLE)
    check("classify: a timeout outranks a missing baseline",
          classify(Run("", None, True), None) == TIMEOUT)

    # -- the exit-code contract ------------------------------------------------
    check("exit: every fact OK is 0", verdict_exit([OK, OK]) == EXIT_OK)
    check("exit: any DRIFT is 1", verdict_exit([OK, DRIFT, UNAVAILABLE]) == EXIT_DRIFT)
    check("exit: a TIMEOUT is 1", verdict_exit([OK, TIMEOUT]) == EXIT_DRIFT)
    check("exit: unbaselined without drift is 3, not 0",
          verdict_exit([OK, UNAVAILABLE]) == EXIT_UNVERIFIED)

    # -- the bash bridge -------------------------------------------------------
    bash = find_bash()
    root = repo_root()
    worktrees_before = subprocess.run(["git", "worktree", "list"], cwd=root,
                                      capture_output=True, text=True).stdout
    quoted = run_bash(bash, """printf '%s\\n' "a 'b' c" | grep -c "a 'b' c" """, root)
    check("bash: a command carrying embedded double AND single quotes answers correctly",
          quoted.code == 0 and quoted.lines() == ["1"],
          "PowerShell 5.1 would mangle this into a false-empty; got %r/%r"
          % (quoted.code, quoted.output))
    repo_probe = run_bash(bash, "grep -n \"split ','\" scripts/board.ps1", root)
    check("bash: P12-A's F4 pattern returns a hit rather than a silent false-empty",
          repo_probe.code == 0 and repo_probe.lines(),
          "got exit=%r output=%r" % (repo_probe.code, repo_probe.output))
    absent = run_bash(bash, "grep -e zzz_no_such_token_zzz CLAUDE.md", root)
    check("bash: exit code is captured SEPARATELY from stdout (the absence shape)",
          absent.code == 1 and absent.output == "",
          "got exit=%r output=%r" % (absent.code, absent.output))
    coded = run_bash(bash, "echo hi; exit 7", root)
    check("bash: a non-zero exit is reported, not swallowed by the pipe",
          coded.code == 7 and coded.lines() == ["hi"],
          "got exit=%r output=%r" % (coded.code, coded.output))

    # -- the refusal path (brief_check.py's E4 guard, reached through the import) --
    refused = ""
    try:
        parse_front_matter(_fixture("bad-escape.md"))
    except BriefError as err:
        refused = str(err)
    check("refusal: the E4 guard fires on a double-quoted rederive carrying an escape",
          "F1" in refused and "rederive" in refused, refused or "no BriefError raised")
    check("refusal: the guard does NOT fire on the single-quoted form of the same command",
          "F2" not in refused, refused)
    code, text = quietly(cmd_check, [_fixture("bad-escape.md")])
    check("refusal: precheck exits 2 and runs nothing", code == EXIT_REFUSED and "REFUSED" in text,
          "exit=%r" % code)

    # -- the drift path, end to end through a real worktree ---------------------
    code, text = quietly(cmd_check, [_fixture("drift.md")])
    check("drift: the drifted fact is reported DRIFT", "D1  " + DRIFT in text, text[-400:])
    check("drift: the unchanged fact beside it is still OK", "D2  " + OK in text, text[-400:])
    check("drift: the run exits 1", code == EXIT_DRIFT, "exit=%r" % code)

    # -- the baseline-unavailable path, end to end ------------------------------
    code, text = quietly(cmd_check, [_fixture("unbaselined.md")])
    check("unbaselined: reported BASELINE-UNAVAILABLE, with git's own error kept",
          "U1  " + UNAVAILABLE in text and "no baseline" in text, text[-400:])
    check("unbaselined: the run exits 3 -- not 0, because nothing was checked",
          code == EXIT_UNVERIFIED, "exit=%r" % code)

    # -- no worktree is left behind ---------------------------------------------
    # Asserted against the list taken BEFORE the runs above, not against a bare
    # count of 1: a caller may legitimately be holding its own worktree while
    # this runs, and asserting "exactly one worktree exists" would fail on that
    # rather than on anything precheck did. The claim is that precheck cleaned up
    # after ITSELF, so that is what is checked.
    listed = subprocess.run(["git", "worktree", "list"], cwd=root,
                            capture_output=True, text=True).stdout
    check("cleanup: no precheck worktree survives the runs above",
          "precheck-worktrees-" not in listed
          and sorted(listed.split("\n")) == sorted(worktrees_before.split("\n")),
          "before=%r after=%r" % (worktrees_before, listed))

    failed = [row for row in results if not row[1]]
    for name, ok, detail in results:
        print("  %-4s %s%s" % ("ok" if ok else "FAIL", name,
                               ("  <- " + detail) if detail and not ok else ""))
    print("self-test: %s -- %d checks, %d failed"
          % ("FAIL" if failed else "PASS", len(results), len(failed)))
    return 1 if failed else 0


def usage(detail):
    print("usage: precheck.py <brief>")
    print("       precheck.py self-test")
    if detail:
        print("expected: precheck.py %s" % detail)
    return EXIT_REFUSED


def main(argv):
    # A claim is free prose and briefs carry em-dashes. sys.stdout defaults to
    # cp1252 here, so an em-dash leaves as byte 0x97, and anything decoding the
    # capture as UTF-8 -- the shell that redirects this into an evidence file,
    # among others -- renders it as a replacement character. Force UTF-8 out, so
    # what lands in docs/** is what the brief actually says. Same family as
    # CLAUDE.md's BOM-less-.ps1 trap: a tool that generates prose can silently
    # corrupt its own output, and in an evidence-integrity repo the corrupted
    # artifact IS the record.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    if not argv:
        return usage(None)
    try:
        if argv[0] in ("self-test", "--self-test"):
            return cmd_self_test(argv[1:])
        return cmd_check(argv)
    except BriefError as err:
        print("precheck: ERROR -- %s" % err)
        return EXIT_REFUSED


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
