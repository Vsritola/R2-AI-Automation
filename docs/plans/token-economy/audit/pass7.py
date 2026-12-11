"""Pass 7: split the session preamble into its components."""
import json, glob, os, re, statistics, collections
os.chdir(os.path.expanduser('~/.claude/projects/C--Users-maddv-Projects-R2-AI'))
CPT = 1.855
first_user = []      # chars of the very first user message
parts = collections.Counter(); partn = collections.Counter()
call1 = []
recent = []          # (mtime, path) to look at newest sessions only for current shape

for p in sorted(glob.glob('*.jsonl')):
    recent.append((os.path.getmtime(p), p))
recent.sort(reverse=True)

for mt, p in recent:
    got_user = False; c1 = None
    for line in open(p, encoding='utf-8', errors='replace'):
        try: d = json.loads(line)
        except Exception: continue
        if d.get('type') == 'user' and not got_user:
            m = d.get('message') or {}
            c = m.get('content')
            txt = c if isinstance(c, str) else ''.join(
                b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text') if isinstance(c, list) else ''
            if not txt.strip():
                continue
            got_user = True
            first_user.append(len(txt))
            # split the system-reminder payloads by their identifying first line
            for mm in re.finditer(r'<system-reminder>(.*?)</system-reminder>', txt, re.S):
                body = mm.group(1)
                head = body.strip()[:90].replace('\n', ' ')
                if 'CLAUDE.md' in body[:400] or 'project instructions' in body[:400]:
                    key = 'CLAUDE.md + MEMORY.md injection'
                elif 'gitStatus' in body[:200] or 'git status' in body[:200]:
                    key = 'git status block'
                elif 'Attribution' in body[:200]:
                    key = 'attribution block'
                else:
                    key = 'other reminder: ' + head[:50]
                parts[key] += len(body); partn[key] += 1
            # non-reminder remainder = the actual user prompt + hook context
            rem = re.sub(r'<system-reminder>.*?</system-reminder>', '', txt, flags=re.S)
            parts['user prompt + SessionStart hook context'] += len(rem)
            partn['user prompt + SessionStart hook context'] += 1
        if d.get('type') == 'assistant' and c1 is None:
            u = (d.get('message') or {}).get('usage') or {}
            c1 = (u.get('cache_read_input_tokens', 0) or 0) + (u.get('cache_creation_input_tokens', 0) or 0) + (u.get('input_tokens', 0) or 0)
            call1.append(c1)
            break

print('=' * 82)
print('WHAT IS IN THE 71,835-TOKEN SESSION PREAMBLE')
print('=' * 82)
print(f'  measured call-1 context: median {int(statistics.median(call1)):,} tok  (n={len(call1)})')
fu = int(statistics.median(first_user))
print(f'  median first user message: {fu:,} chars = ~{int(fu/CPT):,} tok')
print()
print('  first-message components (median chars per session, tokens at 0.539/char):')
n = max(partn.values()) if partn else 1
for k, v in parts.most_common(10):
    per = v // max(partn[k], 1)
    print(f'    {k:52s} {per:>8,} ch  ~{int(per/CPT):>7,} tok  (in {partn[k]} sessions)')
resid = int(statistics.median(call1)) - int(fu / CPT)
print()
print(f'  => system prompt + tool schemas + skills listing (residual): ~{resid:,} tok')
print(f'     i.e. {resid*100//int(statistics.median(call1))}% of the preamble is harness-side,'
      f' {100 - resid*100//int(statistics.median(call1))}% is repo/session-side')

# repo file sizes -> token estimate
print()
print('=' * 82)
print('REPO-SIDE INJECTIONS, measured on disk')
print('=' * 82)
R = r'C:\Users\maddv\Projects\R2-AI'
M = os.path.expanduser(r'~/.claude/projects/C--Users-maddv-Projects-R2-AI/memory')
for label, path in [('CLAUDE.md', os.path.join(R, 'CLAUDE.md')),
                    ('MEMORY.md (index only)', os.path.join(M, 'MEMORY.md'))]:
    try:
        b = os.path.getsize(path)
        print(f'  {label:26s} {b:>8,} bytes  ~{int(b/2.9):>7,} tok (prose ~0.34 tok/ch)')
    except OSError:
        pass
tot = 0; cnt = 0
for f in glob.glob(os.path.join(M, '*.md')):
    if os.path.basename(f) != 'MEMORY.md':
        tot += os.path.getsize(f); cnt += 1
print(f'  {"memory bodies (not loaded)":26s} {tot:>8,} bytes across {cnt} files')
