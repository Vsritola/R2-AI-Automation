import json, glob, os, collections, re
os.chdir(os.path.expanduser('~/.claude/projects/C--Users-maddv-Projects-R2-AI'))
CPT = 1.855
BS = chr(92)
cat_rx = re.compile(r'\b(cat|head|tail|sed -n|Get-Content)\b')
srch_rx = re.compile(r'\b(grep|rg|Select-String)\b')
FILE = re.compile(r'[\w./' + BS + r'-]+\.(?:md|py|txt|ps1|json|js|cs|xaml|yml|yaml|html|jsonl|sh)')
target = collections.Counter(); tcount = collections.Counter()
gtarget = collections.Counter(); gcount = collections.Counter()
big = []

def res_text(b):
    c = b.get('content')
    if isinstance(c, str): return c
    if isinstance(c, list):
        return '\n'.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
    return ''

def base(p):
    return os.path.basename(p.replace(BS, '/'))

for p in sorted(glob.glob('*.jsonl')):
    lines = open(p, encoding='utf-8', errors='replace').readlines()
    seen = set(); ncalls = 0
    for line in lines:
        try: d = json.loads(line)
        except Exception: continue
        if d.get('type') == 'assistant':
            rid = d.get('requestId') or (d.get('message') or {}).get('id')
            if rid and rid not in seen:
                seen.add(rid); ncalls += 1
    done = 0; id2 = {}; live = set(seen)
    for line in lines:
        try: d = json.loads(line)
        except Exception: continue
        m = d.get('message')
        if not isinstance(m, dict): continue
        if d.get('type') == 'assistant':
            rid = d.get('requestId') or m.get('id')
            if rid and rid in live:
                live.discard(rid); done += 1
            c = m.get('content')
            if isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get('type') == 'tool_use':
                        id2[b.get('id')] = (b.get('name'), b.get('input') or {})
        elif d.get('type') == 'user':
            c = m.get('content')
            if not isinstance(c, list): continue
            for b in c:
                if not isinstance(b, dict) or b.get('type') != 'tool_result': continue
                tu = id2.get(b.get('tool_use_id'))
                if not tu: continue
                name, inp = tu
                if name not in ('Bash', 'PowerShell'): continue
                cmd = str(inp.get('command', '')); n = len(res_text(b))
                rem = max(ncalls - done, 0); carry = n / CPT * rem
                if cat_rx.search(cmd):
                    fs = FILE.findall(cmd)
                    key = base(fs[0]) if fs else '(no file token)'
                    target[key] += carry; tcount[key] += 1
                    if carry > 2_000_000:
                        big.append((carry, 'cat', p[:8], cmd[:95].replace('\n', ' '), n))
                elif srch_rx.search(cmd):
                    fs = FILE.findall(cmd)
                    key = base(fs[-1]) if fs else '(repo-wide / no file arg)'
                    gtarget[key] += carry; gcount[key] += 1
                    if carry > 2_000_000:
                        big.append((carry, 'grep', p[:8], cmd[:95].replace('\n', ' '), n))

print('=' * 84)
print('A. cat/head/sed/tail - 25.8% of all carry - WHAT IS BEING READ')
print('=' * 84)
print(f"  {'target file':44s} {'reads':>6s} {'carry tokens':>15s}")
for k, v in target.most_common(24):
    print(f'  {k:44s} {tcount[k]:>6,} {int(v):>15,}')
print(f'\n  TOTAL {int(sum(target.values())):,} carry tokens over {sum(tcount.values()):,} calls')
print()
print('=' * 84)
print('B. grep/search - 11.6% of all carry - WHAT IS BEING SEARCHED')
print('=' * 84)
for k, v in gtarget.most_common(20):
    print(f'  {k:44s} {gcount[k]:>6,} {int(v):>15,}')
print(f'\n  TOTAL {int(sum(gtarget.values())):,} carry tokens over {sum(gcount.values()):,} calls')
print()
print('=' * 84)
print('C. INDIVIDUAL SHELL READS COSTING >2M CARRY TOKENS EACH')
print('=' * 84)
for carry, kind, sid, cmd, n in sorted(big, reverse=True)[:22]:
    print(f'  {int(carry):>11,}  {n:>7,}ch [{kind:4s}] {sid} {cmd}')
