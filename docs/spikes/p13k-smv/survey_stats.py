"""Compute the P13-K survey table from survey.tsv.

Every number in SURVEY.md and SUMMARY.md comes out of this script. Nothing
is typed by hand: the judgement lives in survey.tsv's IN/OUT column, the
arithmetic lives here, and the two are kept apart on purpose so a reader
can disagree with a classification without having to re-check the sums.

It also cross-checks survey.tsv against the corpus on disk -- every fixture
directory and every .st file named in the table must exist, and every .st
file in eval/defects must appear in the table. A survey that quietly missed
a file would otherwise report a fraction over the wrong population.

THROWAWAY SPIKE ARTIFACT (P13-K). Nothing imports this and no test runs it.

    python docs/spikes/p13k-smv/survey_stats.py <survey.tsv> <eval/defects>
"""

import collections
import os
import sys

# The tie-break, stated here rather than chosen after the numbers were seen:
# nearest to the median by absolute distance; ties to the larger construct
# count (more surface, so the measurement rests on less of any single call);
# any remaining tie to the lexicographically first fixture id.
TIE_BREAK = "abs distance to median, then larger construct count, then fixture id"


def load(path):
    rows = []
    with open(path, encoding="utf-8") as handle:
        header = handle.readline().rstrip("\n").split("\t")
        for line in handle:
            if not line.strip():
                continue
            rows.append(dict(zip(header, line.rstrip("\n").split("\t"))))
    return rows


def median(values):
    ordered = sorted(values)
    count = len(ordered)
    middle = count // 2
    if count % 2 == 1:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2.0


def main():
    tsv_path, corpus_root = sys.argv[1], sys.argv[2]
    rows = load(tsv_path)

    per_fixture = collections.OrderedDict()
    for row in rows:
        bucket = per_fixture.setdefault(
            row["fixture"], {"units": 0, "in": 0, "out": 0, "files": set()}
        )
        bucket["units"] += 1
        bucket["in" if row["verdict"] == "IN" else "out"] += 1
        bucket["files"].add(row["file"])

    print("=== CORPUS CROSS-CHECK ===")
    problems = []
    surveyed_files = {(r["fixture"], r["file"]) for r in rows}
    on_disk = set()
    for fixture in sorted(os.listdir(corpus_root)):
        directory = os.path.join(corpus_root, fixture)
        if not os.path.isdir(directory):
            continue
        for name in os.listdir(directory):
            if name.endswith(".st"):
                on_disk.add((fixture, name))
    missing_from_table = on_disk - surveyed_files
    not_on_disk = surveyed_files - on_disk
    for pair in sorted(missing_from_table):
        problems.append("ON DISK BUT NOT SURVEYED: %s/%s" % pair)
    for pair in sorted(not_on_disk):
        problems.append("SURVEYED BUT NOT ON DISK: %s/%s" % pair)
    print("fixture directories on disk : %d" % len({f for f, _ in on_disk}))
    print("fixture ids in survey.tsv   : %d" % len(per_fixture))
    print(".st files on disk           : %d" % len(on_disk))
    print(".st files in survey.tsv     : %d" % len(surveyed_files))
    for problem in problems:
        print(problem)
    print("cross-check                 : %s" % ("FAIL" if problems else "PASS"))
    print()

    print("=== PER-FIXTURE IN-SUBSET FRACTION ===")
    header = "%-34s %6s %5s %5s %9s" % (
        "fixture", "units", "in", "out", "in-subset",
    )
    print(header)
    print("-" * len(header))
    fractions = {}
    for fixture, bucket in per_fixture.items():
        pct = 100.0 * bucket["in"] / bucket["units"]
        fractions[fixture] = pct
        print(
            "%-34s %6d %5d %5d %8.1f%%"
            % (fixture, bucket["units"], bucket["in"], bucket["out"], pct)
        )
    print()

    total_units = sum(b["units"] for b in per_fixture.values())
    total_in = sum(b["in"] for b in per_fixture.values())
    total_out = sum(b["out"] for b in per_fixture.values())
    print("=== SET-WIDE ===")
    print("constructs classified : %d" % total_units)
    print("in subset             : %d" % total_in)
    print("out of subset         : %d" % total_out)
    print("SET-WIDE IN-SUBSET    : %.1f%%  (%d/%d)"
          % (100.0 * total_in / total_units, total_in, total_units))
    print()

    ordered = sorted(fractions.values())
    med = median(ordered)
    print("=== MEDIAN AND THE CHOICE ===")
    print("sorted per-fixture fractions : %s"
          % ", ".join("%.1f" % value for value in ordered))
    print("MEDIAN OF THE TWELVE         : %.2f%%" % med)
    print("tie-break rule               : %s" % TIE_BREAK)
    ranked = sorted(
        fractions.items(),
        key=lambda item: (
            abs(item[1] - med),
            -per_fixture[item[0]]["units"],
            item[0],
        ),
    )
    print()
    print("%-34s %9s %10s %6s" % ("candidate", "in-subset", "|dist|", "units"))
    for fixture, pct in ranked[:4]:
        print("%-34s %8.1f%% %9.2f %6d"
              % (fixture, pct, abs(pct - med), per_fixture[fixture]["units"]))
    chosen, chosen_pct = ranked[0]
    print()
    print("CHOSEN FOR TRANSLATION : %s" % chosen)
    print("ITS SURVEYED FRACTION  : %.1f%%" % chosen_pct)
    print("SET MEDIAN             : %.2f%%" % med)
    print()

    print("=== DISTRIBUTION SHAPE ===")
    gaps = []
    for index in range(1, len(ordered)):
        gaps.append((ordered[index] - ordered[index - 1], ordered[index - 1], ordered[index]))
    widest = max(gaps)
    print("widest gap between adjacent fractions : %.1f points (%.1f%% -> %.1f%%)"
          % widest)
    low = [value for value in ordered if value <= widest[1]]
    high = [value for value in ordered if value >= widest[2]]
    print("cluster below the gap : %d fixtures, %.1f%% to %.1f%%"
          % (len(low), min(low), max(low)))
    print("cluster above the gap : %d fixtures, %.1f%% to %.1f%%"
          % (len(high), min(high), max(high)))
    print("fixtures inside the gap : %d"
          % len([v for v in ordered if widest[1] < v < widest[2]]))
    print()

    print("=== OUT-OF-SUBSET REASONS, RANKED ===")
    reasons = collections.Counter(
        row["reason"] for row in rows if row["verdict"] == "OUT"
    )
    for reason, count in reasons.most_common():
        print("%-20s %4d  %5.1f%% of all out-of-subset constructs"
              % (reason, count, 100.0 * count / total_out))
    print()
    print("=== IN-SUBSET REASONS, RANKED ===")
    reasons_in = collections.Counter(
        row["reason"] for row in rows if row["verdict"] == "IN"
    )
    for reason, count in reasons_in.most_common():
        print("%-20s %4d  %5.1f%% of all in-subset constructs"
              % (reason, count, 100.0 * count / total_in))

    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
