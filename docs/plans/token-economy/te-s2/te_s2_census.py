"""TE-S2 memory census. READ-ONLY. usage: python te_s2_census.py <memory dir>

Prints one fact per line, so two runs diff cleanly and a RESULT can quote a line.
Names and counts only -- never a memory file's body or an index hook, because the
evidence file is pushed and memory text is not repository content."""
import collections
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = sys.argv[1]
ENTRY_RE = re.compile(r"^- \[[^\]]*\]\(([^)]+)\)")
LINK_RE = re.compile(r"\[\[([A-Za-z0-9_.\-]+)\]\]")


def read(f):
    with open(os.path.join(D, f), encoding="utf-8", errors="replace") as h:
        return h.read()


files = sorted(f for f in os.listdir(D) if os.path.isfile(os.path.join(D, f)))
subdirs = sorted(f for f in os.listdir(D) if os.path.isdir(os.path.join(D, f)))
topics = [f for f in files if f != "MEMORY.md"]
name_of = {}
for f in topics:
    m = re.match(r"^---\r?\n(.*?)\r?\n---", read(f), re.S)
    n = re.search(r"^name:\s*(.+?)\s*$", m.group(1), re.M) if m else None
    name_of[f] = n.group(1).strip().strip('"') if n else None
by_name = collections.defaultdict(list)
for f, n in name_of.items():
    by_name[n].append(f)

idx = read("MEMORY.md")
lines = idx.splitlines()
entries = [m.group(1) for L in lines for m in [ENTRY_RE.match(L)] if m]
nonentry = [L for L in lines if L.strip() and not ENTRY_RE.match(L)]
indexed = set(entries)

out = {}
dangling = collections.defaultdict(set)
for f in topics:
    tg = set()
    for L in LINK_RE.findall(read(f)):
        hit = by_name.get(L) or ([L + ".md"] if (L + ".md") in name_of else [])
        if hit:
            tg.update(hit)
        else:
            dangling[L].add(f)
    out[f] = tg

via = {}
queue = [t for t in entries if t in out]
for t in queue:
    via[t] = t
i = 0
while i < len(queue):
    f = queue[i]
    i += 1
    for g in sorted(out.get(f, ())):
        if g not in via:
            via[g] = via[f]
            queue.append(g)

text = idx
print("topic_files %d" % len(topics))
print("non_md_files %d %s" % (len([f for f in files if not f.endswith(".md")]),
                              [f for f in files if not f.endswith(".md")]))
print("subdirectories %d %s" % (len(subdirs), subdirs))
print("no_frontmatter_name %d %s" % (sum(1 for n in name_of.values() if not n),
                                     sorted(f for f, n in name_of.items() if not n)))
print("duplicate_names %d %s" % (sum(1 for fs in by_name.values() if len(fs) > 1),
                                 sorted(n for n, fs in by_name.items() if len(fs) > 1 and n)))
print("index_entries %d" % len(entries))
print("index_nonentry_lines %d" % len(nonentry))
print("index_missing_targets %d %s" % (sum(1 for t in entries if t not in name_of),
                                       [t for t in entries if t not in name_of]))
print("index_duplicate_targets %d %s" % (len(entries) - len(indexed),
                                         sorted(t for t, c in collections.Counter(entries).items() if c > 1)))
print("unindexed %d" % sum(1 for f in topics if f not in indexed))
print("orphans %d %s" % (sum(1 for f in topics if f not in via),
                         sorted(f for f in topics if f not in via)))
print("dangling_distinct %d" % len(dangling))
print("MEMORY_md bytes %d lines %d chars %d est_tokens %d (0.387 tok/char, 0166 C9 -- an ESTIMATE)"
      % (len(text.encode("utf-8")), len(lines), len(text), round(len(text) * 0.387)))
for L in sorted(dangling):
    print("DANGLING %s <- %s" % (L, ",".join(sorted(dangling[L]))))
for f in topics:
    if f not in indexed and f in via:
        print("UNINDEXED %s via %s" % (f, via[f]))
