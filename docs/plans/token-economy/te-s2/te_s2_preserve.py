"""TE-S2 fact-preservation check. READ-ONLY.
usage: python te_s2_preserve.py <pre dir> <post dir> <dispositions.json>

<pre dir> is the dated copy taken before any edit; <post dir> is the consolidated
memory directory. dispositions.json maps a memory FILENAME to an object:
  {"disposition": "KEEP-HUB|KEEP-RULE|KEEP-LIVE|DEMOTE|MERGE|NEW",
   "hub": "<hub filename, DEMOTE only>", "into": "<target filename, MERGE only>",
   "fix": "<why a kept line's text changed, optional>", "reason": "<one line>"}
An index line left byte-identical needs no entry. Everything else does.
Prints FAIL lines and a final RESULT; exit 1 on any FAIL. Names and tokens only --
never a body line -- except a missing MERGE line, which is printed by line number."""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PRE, POST, DISP = sys.argv[1], sys.argv[2], sys.argv[3]
ENTRY_RE = re.compile(r"^- \[[^\]]*\]\(([^)]+)\)(.*)$")
TITLE_RE = re.compile(r"^- \[([^\]]*)\]")
TOKEN_RE = re.compile(r"`([^`]+)`|\b(\d[\d.,:/%x-]*\d|\d)\b|\b([A-Z][A-Z0-9_-]{2,})\b")
VALID = {"KEEP-HUB", "KEEP-RULE", "KEEP-LIVE", "DEMOTE", "MERGE", "NEW"}
fails = []


def read(d, f):
    with open(os.path.join(d, f), encoding="utf-8", errors="replace") as h:
        return h.read()


def index(d):
    got = {}
    for L in read(d, "MEMORY.md").splitlines():
        m = ENTRY_RE.match(L)
        if m:
            got[m.group(1)] = L
    return got


def name(d, f):
    m = re.search(r"^name:\s*(.+?)\s*$", read(d, f), re.M)
    return m.group(1).strip().strip('"') if m else None


def tokens(line):
    t = TITLE_RE.match(line)
    s = (t.group(1) if t else "") + " " + ENTRY_RE.match(line).group(2)
    return sorted(set(a or b or c for a, b, c in TOKEN_RE.findall(s)))


def body_lines(text):
    m = re.match(r"^---\r?\n.*?\r?\n---\r?\n?(.*)$", text, re.S)
    body = m.group(1) if m else text
    return [" ".join(L.split()) for L in body.splitlines() if L.strip()]


disp = json.load(open(DISP, encoding="utf-8"))
for f, d in disp.items():
    if d.get("disposition") not in VALID:
        fails.append("FAIL bad-disposition %s %r" % (f, d.get("disposition")))
    if not d.get("reason"):
        fails.append("FAIL no-reason %s" % f)
pre_idx, post_idx = index(PRE), index(POST)
pre_files = set(os.listdir(PRE)) - {"MEMORY.md"}
post_files = set(os.listdir(POST)) - {"MEMORY.md"}
post_all = {f: read(POST, f) for f in post_files}

for f in sorted(pre_files - post_files):
    d = disp.get(f, {})
    if d.get("disposition") != "MERGE":
        fails.append("FAIL file-removed-without-MERGE %s" % f)
        continue
    into = d.get("into")
    if into not in post_files:
        fails.append("FAIL merge-target-missing %s -> %s" % (f, into))
        continue
    target = " ".join(post_all[into].split())
    for n, L in enumerate(body_lines(read(PRE, f)), 1):
        if L.startswith("Related:") or L.startswith("Hub:"):
            continue
        if L not in target:
            fails.append("FAIL merge-line-not-in-target %s body-line %d -> %s" % (f, n, into))
    nm = name(PRE, f)
    for g, t in post_all.items():
        if nm and ("[[%s]]" % nm) in t:
            fails.append("FAIL link-still-names-merged-file %s in %s" % (nm, g))
for f in sorted(post_files - pre_files):
    if disp.get(f, {}).get("disposition") != "NEW":
        fails.append("FAIL file-added-without-NEW %s" % f)

for f, line in sorted(pre_idx.items()):
    if post_idx.get(f) == line:
        continue
    d = disp.get(f)
    if d is None:
        fails.append("FAIL index-line-changed-without-disposition %s" % f)
        continue
    kind = d.get("disposition")
    if f in post_idx:
        if kind not in ("KEEP-HUB", "KEEP-RULE", "KEEP-LIVE"):
            fails.append("FAIL still-indexed-but-disposition-%s %s" % (kind, f))
        lost = [t for t in tokens(line) if t not in post_idx[f] and t not in post_all.get(f, "")]
        if lost and not d.get("fix"):
            fails.append("FAIL kept-line-lost-tokens-without-fix %s %s" % (f, lost))
        continue
    if kind == "MERGE":
        into = d.get("into")
        where = post_all.get(into, "") + post_idx.get(into, "")
    elif kind == "DEMOTE":
        hub = d.get("hub")
        if hub not in post_idx:
            fails.append("FAIL demote-hub-not-indexed %s -> %s" % (f, hub))
            continue
        nm = name(POST, f) if f in post_files else None
        if not nm or ("[[%s]]" % nm) not in post_all.get(hub, ""):
            fails.append("FAIL demote-hub-does-not-link %s -> %s" % (f, hub))
            continue
        where = post_all.get(f, "") + post_all.get(hub, "")
    else:
        fails.append("FAIL unindexed-but-disposition-%s %s" % (kind, f))
        continue
    lost = [t for t in tokens(line) if t not in where]
    if lost:
        fails.append("FAIL removed-line-tokens-not-preserved %s %s" % (f, lost))

for f in sorted(set(post_idx) - set(pre_idx)):
    if disp.get(f, {}).get("disposition") not in ("NEW", "KEEP-HUB", "KEEP-RULE", "KEEP-LIVE"):
        fails.append("FAIL index-line-added-without-disposition %s" % f)

for L in fails:
    print(L)
changed = sorted(f for f in pre_files & post_files if read(PRE, f) != post_all[f])
print("files_changed %d %s" % (len(changed), changed))
print("files_added %d %s" % (len(post_files - pre_files), sorted(post_files - pre_files)))
print("files_removed %d %s" % (len(pre_files - post_files), sorted(pre_files - post_files)))
print("RESULT preserve: %s -- %d FAIL line(s)" % ("PASS" if not fails else "FAIL", len(fails)))
sys.exit(1 if fails else 0)
