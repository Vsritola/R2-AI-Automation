"""TE-S2 mutation drill for te_s2_census.py and te_s2_preserve.py. Works ONLY on copies.
usage: python te_s2_drill.py <memory dir to copy FROM> <empty work dir> <dir holding the checkers>

Every case builds a fresh copy, breaks it one way, and asserts the checker catches it
(exit code AND the FAIL token). A case the checker misses prints ESCAPED. Nothing is
deleted: a 'removed' file is moved into <work>/moved-<case>/."""
import json
import os
import re
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SRC, WORK, TOOLS = sys.argv[1], sys.argv[2], sys.argv[3]
PRE = os.path.join(WORK, "pre")
shutil.copytree(SRC, PRE)
ENTRY_RE = re.compile(r"^- \[[^\]]*\]\(([^)]+)\)(.*)$")
TITLE_RE = re.compile(r"^- \[([^\]]*)\]")
TOKEN_RE = re.compile(r"`([^`]+)`|\b(\d[\d.,:/%x-]*\d|\d)\b|\b([A-Z][A-Z0-9_-]{2,})\b")
results = []


def rd(p):
    with open(p, encoding="utf-8", errors="replace") as h:
        return h.read()


def wr(p, s):
    with open(p, "w", encoding="utf-8", newline="") as h:
        h.write(s)


def name_of(d, f):
    return re.search(r"^name:\s*(.+?)\s*$", rd(os.path.join(d, f)), re.M).group(1).strip().strip('"')


def tokens(line):
    t = TITLE_RE.match(line)
    s = (t.group(1) if t else "") + " " + ENTRY_RE.match(line).group(2)
    return sorted(set(a or b or c for a, b, c in TOKEN_RE.findall(s)))


def fresh(case):
    post = os.path.join(WORK, case)
    shutil.copytree(PRE, post)
    return post


def drop_index_line(post, target, replacement=None):
    p = os.path.join(post, "MEMORY.md")
    out = []
    for L in rd(p).splitlines(True):
        m = ENTRY_RE.match(L.rstrip("\r\n"))
        if m and m.group(1) == target:
            if replacement is not None:
                out.append(replacement)
            continue
        out.append(L)
    wr(p, "".join(out))


def preserve(case, post, disp, expect_rc, expect_token):
    dp = os.path.join(WORK, case + ".json")
    wr(dp, json.dumps(disp))
    p = subprocess.run([sys.executable, os.path.join(TOOLS, "te_s2_preserve.py"), PRE, post, dp],
                       capture_output=True, encoding="utf-8", errors="replace")
    ok = p.returncode == expect_rc and expect_token in p.stdout
    results.append(ok)
    print("DRILL %-24s expect rc=%d [%s] got rc=%d  %s"
          % (case, expect_rc, expect_token, p.returncode, "OK" if ok else "ESCAPED"))
    if not ok:
        print(p.stdout[-600:], p.stderr[-400:])


def census(case, post, key, expect):
    p = subprocess.run([sys.executable, os.path.join(TOOLS, "te_s2_census.py"), post],
                       capture_output=True, encoding="utf-8", errors="replace")
    line = next((L for L in p.stdout.splitlines() if L.startswith(key + " ")), "(missing)")
    ok = p.returncode == 0 and line.split(" ")[1:2] == [str(expect)]
    results.append(ok)
    print("DRILL %-24s expect %s=%s got [%s]  %s" % (case, key, expect, line[:48], "OK" if ok else "ESCAPED"))


idx_lines = [L for L in rd(os.path.join(PRE, "MEMORY.md")).splitlines() if ENTRY_RE.match(L)]
line_of = {ENTRY_RE.match(L).group(1): L for L in idx_lines}
hubs = [t for t, L in line_of.items() if "hub" in L.lower()]
H = hubs[0]
Htext = rd(os.path.join(PRE, H))
alltext = {f: rd(os.path.join(PRE, f)) for f in os.listdir(PRE) if f != "MEMORY.md"}
X = next(t for t, L in line_of.items() if t not in hubs and t in alltext
         and ("[[%s]]" % name_of(PRE, t)) not in Htext
         and any(k not in alltext[t] and k not in Htext for k in tokens(L)))
nX = name_of(PRE, X)
tail = ENTRY_RE.match(line_of[X]).group(2)
title = TITLE_RE.match(line_of[X]).group(1)
Z = next(f for f in sorted(alltext) if f not in line_of and f != X and f != H)
lonely = next((t for t in line_of if t not in hubs and not any(
    ("[[%s]]" % name_of(PRE, t)) in txt for f, txt in alltext.items() if f != t)), None)
print("drill picks: hub=%s leaf=%s unindexed=%s no-inbound=%s" % (H, X, Z, lonely))

post = fresh("A-unchanged")
preserve("A-unchanged", post, {}, 0, "RESULT preserve: PASS")

post = fresh("B-drop-no-disp")
drop_index_line(post, X)
preserve("B-drop-no-disp", post, {}, 1, "index-line-changed-without-disposition")

post = fresh("C-hub-not-linking")
drop_index_line(post, X)
preserve("C-hub-not-linking", post, {X: {"disposition": "DEMOTE", "hub": H, "reason": "drill"}},
         1, "demote-hub-does-not-link")

post = fresh("D-demote-correct")
drop_index_line(post, X)
wr(os.path.join(post, H), Htext.rstrip("\n") + "\n- [[%s]] %s%s\n" % (nX, title, tail))
preserve("D-demote-correct", post, {X: {"disposition": "DEMOTE", "hub": H, "reason": "drill"}},
         0, "RESULT preserve: PASS")

post = fresh("E-demote-token-lost")
drop_index_line(post, X)
wr(os.path.join(post, H), Htext.rstrip("\n") + "\n- [[%s]]\n" % nX)
preserve("E-demote-token-lost", post, {X: {"disposition": "DEMOTE", "hub": H, "reason": "drill"}},
         1, "removed-line-tokens-not-preserved")

post = fresh("F-file-moved-out")
os.makedirs(os.path.join(WORK, "moved-F"))
shutil.move(os.path.join(post, Z), os.path.join(WORK, "moved-F", Z))
preserve("F-file-moved-out", post, {}, 1, "file-removed-without-MERGE")

post = fresh("G-merge-line-lost")
os.makedirs(os.path.join(WORK, "moved-G"))
shutil.move(os.path.join(post, Z), os.path.join(WORK, "moved-G", Z))
preserve("G-merge-line-lost", post, {Z: {"disposition": "MERGE", "into": H, "reason": "drill"}},
         1, "merge-line-not-in-target")

post = fresh("H-file-added")
wr(os.path.join(post, "te-s2-drill-added.md"), "---\nname: te-s2-drill-added\n---\nx\n")
preserve("H-file-added", post, {}, 1, "file-added-without-NEW")

post = fresh("I-kept-line-lost-token")
lost = next(k for k in tokens(line_of[X]) if k not in alltext[X])
drop_index_line(post, X, line_of[X].replace(lost, "") + "\n")
preserve("I-kept-line-lost-token", post, {X: {"disposition": "KEEP-LIVE", "reason": "drill"}},
         1, "kept-line-lost-tokens-without-fix")

if lonely:
    post = fresh("J-orphan")
    drop_index_line(post, lonely)
    census("J-orphan", post, "orphans", 1)
else:
    print("DRILL J-orphan SKIPPED -- every indexed leaf has an inbound link, so dropping one cannot orphan it")

post = fresh("K-dangling")
wr(os.path.join(post, Z), alltext[Z] + "\n[[no-such-memory-te-s2-drill]]\n")
census("K-dangling", post, "dangling_distinct", 15)

post = fresh("L-missing-target")
wr(os.path.join(post, "MEMORY.md"), rd(os.path.join(PRE, "MEMORY.md")) + "- [Ghost](ghost-te-s2-drill.md) - x\n")
census("L-missing-target", post, "index_missing_targets", 1)

print("DRILL-RESULT %d of %d caught, %d ESCAPED" % (sum(results), len(results), len(results) - sum(results)))
sys.exit(0 if all(results) else 1)
