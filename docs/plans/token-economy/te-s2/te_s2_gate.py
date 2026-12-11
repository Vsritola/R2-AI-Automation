"""TE-S2's gate test for TE-S1's burn-in: is any gating number too high for luck?
usage (from the repo root): python te_s2_gate.py <window scan report>

The rule is the operator's answer at TE-S2's authoring (2026-09-15): a number counts
only if the baseline rate would produce at least the window's count with chance
below 0.05 / m, m = the number of gating numbers checked (one-sided exact Poisson,
using quality_scan.py's OWN poisson_cdf, never a reimplementation).
Baseline: TE-S0's scoped all-sessions report, git show 4107aa5 of its evidence,
lines 876-921 -- frozen in a commit, so it cannot drift with the live corpus.
Gating numbers: hard errors, retry-after-error, and every signature the baseline
does not print INDICATIVE ONLY. Exit 0 = the table was computed (read the GATE-TEST
line for the verdict); exit 2 = baseline unreadable; exit 3 = HALT, the inputs are
not the shape this rule was answered against."""
import importlib
import re
import subprocess
import sys

EXPECTED_M = 12
EXPECTED_INDICATIVE = ["MSYS path rewrite"]
ALPHA = 0.05
BASE_REF = "4107aa5:docs/verification/evidence/v2-te-s0-instrument.txt"


def parse(lines):
    calls, nums, indicative = None, {}, []
    for L in lines:
        m = re.match(r"^\s+tool calls\s+:\s+([\d,]+)\s+\(all sessions\)", L)
        if m:
            calls = int(m.group(1).replace(",", ""))
        m = re.match(r"^\s+(hard errors|retry-after-error)\s+:\s+([\d,]+)", L)
        if m:
            nums[m.group(1)] = int(m.group(2).replace(",", ""))
        m = re.match(r"^\s{2}(\S.*?)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+(.*)$", L)
        if m:
            if "INDICATIVE ONLY" in m.group(6):
                indicative.append(m.group(1))
            else:
                nums[m.group(1)] = int(m.group(2))
    return calls, nums, indicative


def chance(poisson_cdf, x, mu):
    # clamped: 1 - cdf underflows to about -4e-16 for a count far above mu
    return 1.0 if x <= 0 else max(0.0, 1.0 - poisson_cdf(x - 1, mu))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.path.insert(0, "scripts/tools")
    poisson_cdf = importlib.import_module("quality_scan").poisson_cdf
    if len(sys.argv) != 2:
        print(__doc__)
        return 3
    proc = subprocess.run(["git", "show", BASE_REF], capture_output=True,
                          encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        print("BASELINE-UNAVAILABLE: git show %s exited %d: %s"
              % (BASE_REF, proc.returncode, proc.stderr.strip()))
        return 2
    N, base, base_ind = parse(proc.stdout.splitlines()[875:921])
    with open(sys.argv[1], encoding="utf-8", errors="replace") as h:
        n, win, win_ind = parse(h.read().splitlines())
    m = len(base)
    thr = ALPHA / m if m else 0.0
    print("baseline  : %s lines 876-921, tool calls (all sessions) %s" % (BASE_REF, N))
    print("window    : %s, tool calls (all sessions) %s" % (sys.argv[1].replace("\\", "/").split("/")[-1], n))
    print("gating    : m = %d numbers; threshold chance < %.2f / %d = %.6f" % (m, ALPHA, m, thr))
    print("indicative: baseline %s | window %s (never gate)" % (base_ind, win_ind))
    if N is None or n is None or n <= 0:
        print("HALT: a report carries no 'tool calls ... (all sessions)' line")
        return 3
    if m != EXPECTED_M or base_ind != EXPECTED_INDICATIVE or sorted(win_ind) != sorted(base_ind):
        print("HALT: expected %d gating numbers and indicative %s; the rule was answered "
              "against that shape" % (EXPECTED_M, EXPECTED_INDICATIVE))
        return 3
    missing = [k for k in base if k not in win]
    if missing:
        print("HALT: the window report lacks %s" % missing)
        return 3
    print()
    print("  %-30s %9s %7s %9s %13s %10s  %s"
          % ("number", "base k", "window", "expected", "chance", "too-high@", "verdict"))
    high = []
    for name, k in base.items():
        x = win[name]
        mu = k / float(N) * n
        p = chance(poisson_cdf, x, mu)
        c = 0
        while chance(poisson_cdf, c, mu) >= thr:
            c += 1
        verdict = "TOO-HIGH" if p < thr else "ok"
        if p < thr:
            high.append(name)
        print("  %-30s %9d %7d %9.3f %13.6g %10d  %s" % (name, k, x, mu, p, c, verdict))
    print()
    if high:
        print("GATE-TEST: TOO-HIGH -- %d of %d too high for luck: %s" % (len(high), m, "; ".join(high)))
    else:
        print("GATE-TEST: CLEAR -- 0 of %d too high for luck" % m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
