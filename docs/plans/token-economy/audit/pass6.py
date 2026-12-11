"""Pass 6: carry cost by DOCUMENT CLASS across every access path, plus session start-up tax."""
import json, glob, os, collections, re, statistics
os.chdir(os.path.expanduser('~/.claude/projects/C--Users-maddv-Projects-R2-AI'))
CPT = 1.855
BS = chr(92)
OUT = r'C:\Users\maddv\AppData\Local\Temp\claude\C--Users-maddv-Projects-R2-AI\6a582f2a-bcab-4b01-a489-a2b0807c61b0\scratchpad'

def norm(p):
    return p.replace(BS, '/').lower()

def klass(path):
    p = norm(path)
    if not p: return None
    if 'progress.md' in p: return 'PROGRESS.md (board)'
    if '/memory/' in p or 'memory' + BS in path.lower(): return 'agent memory files'
    if 'docs/plans/' in p: return 'block briefs (docs/plans)'
    if 'docs/decisions/' in p: return 'decision records'
    if 'docs/verification/evidence' in p: return 'evidence files'
    if 'findings.md' in p or 'docs/verification/review' in p: return 'review FINDINGS'
    if 'pending_ci_records' in p: return 'CI ledger'
    if 'milestone_2_master_outline' in p: return 'MILESTONE_2 outline'
    if 'blueprint' in p: return 'BLUEPRINT'
    if 'skill.md' in p or '.claude/skills' in p: return 'skills (run-block etc)'
    if 'claude.md' in p or 'start_here' in p or 'roadmap.md' in p or 'handoff' in p: return 'CLAUDE.md/START_HERE/ROADMAP'
    if p.endswith('.jsonl') or '.claude/projects' in p: return 'raw session transcripts'
    if '/tests/' in p or '/test_' in p or os.path.basename(p).startswith('test_'): return 'test files'
    if p.endswith('.ps1') or '/scripts/' in p: return 'scripts (.ps1/tools)'
    if 'backend/' in p or 'frontend/' in p or p.endswith(('.py', '.js', '.cs', '.xaml')): return 'product source'
    if 'scratchpad' in p or '/temp/' in p: return 'scratchpad temp files'
    return 'other'

FILE = re.compile(r'[\w./' + BS + r':-]+\.(?:md|py|txt|ps1|json|js|cs|xaml|yml|yaml|html|jsonl|sh)')
cls_carry = collections.Counter(); cls_n = collections.Counter(); cls_raw = collections.Counter()
startup = collections.Counter()          # class -> carry within first 15 calls of a session
sess_calls = []
early_read_tok = []                      # per session: tokens pulled in before call 15
first_prod = []                          # per session: ordinal of first Write/Edit
def res_text(b):
    c = b.get('content')
    if isinstance(c, str): return c
    if isinstance(c, list):
        return '\n'.join(x.get('text','') for x in c if isinstance(x,dict) and x.get('type')=='text')
    return ''

for p in sorted(glob.glob('*.jsonl')):
    lines = open(p, encoding='utf-8', errors='replace').readlines()
    seen = set(); ncalls = 0
    for line in lines:
        try: d = json.loads(line)
        except Exception: continue
        if d.get('type') == 'assistant':
            rid = d.get('requestId') or (d.get('message') or {}).get('id')
            if rid and rid not in seen: seen.add(rid); ncalls += 1
    if ncalls < 3: continue
    sess_calls.append(ncalls)
    live = set(seen); done = 0; id2 = {}; early = 0; fp = None
    for line in lines:
        try: d = json.loads(line)
        except Exception: continue
        m = d.get('message')
        if not isinstance(m, dict): continue
        if d.get('type') == 'assistant':
            rid = d.get('requestId') or m.get('id')
            if rid and rid in live: live.discard(rid); done += 1
            c = m.get('content')
            if isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get('type') == 'tool_use':
                        nm = b.get('name'); inp = b.get('input') or {}
                        id2[b.get('id')] = (nm, inp)
                        if nm in ('Write', 'Edit') and fp is None:
                            f = norm(str(inp.get('file_path', '')))
                            if 'scratchpad' not in f and '/temp/' not in f:
                                fp = done
                        # tool INPUT we authored also occupies context
                        if nm in ('Write', 'Edit'):
                            k = klass(str(inp.get('file_path', ''))) or 'other'
                            tk = len(json.dumps(inp)) / CPT
                            rem = max(ncalls - done, 0)
                            cls_carry['WRITE-INPUT ' + k] += tk * rem
                            cls_raw['WRITE-INPUT ' + k] += tk
                            cls_n['WRITE-INPUT ' + k] += 1
        elif d.get('type') == 'user':
            c = m.get('content')
            if not isinstance(c, list): continue
            for b in c:
                if not isinstance(b, dict) or b.get('type') != 'tool_result': continue
                tu = id2.get(b.get('tool_use_id'))
                if not tu: continue
                nm, inp = tu
                n = len(res_text(b)); rem = max(ncalls - done, 0)
                tk = n / CPT; carry = tk * rem
                if nm == 'Read':
                    k = klass(str(inp.get('file_path', '')))
                elif nm in ('Bash', 'PowerShell'):
                    cmd = str(inp.get('command', ''))
                    fs = FILE.findall(cmd)
                    ks = [klass(f) for f in fs]
                    ks = [x for x in ks if x]
                    k = collections.Counter(ks).most_common(1)[0][0] if ks else 'shell (no file arg)'
                elif nm in ('Grep', 'Glob'):
                    k = klass(str(inp.get('path', '') or inp.get('glob', ''))) or 'repo-wide search'
                else:
                    k = 'tool:' + str(nm)
                k = k or 'other'
                cls_carry[k] += carry; cls_raw[k] += tk; cls_n[k] += 1
                if done <= 15:
                    startup[k] += carry; early += tk
    early_read_tok.append(early)
    if fp: first_prod.append(fp)

TOT = sum(cls_carry.values())
print('=' * 90)
print('CARRY COST BY DOCUMENT CLASS  (every access path: Read + cat/sed + grep + our own Write payloads)')
print('=' * 90)
print(f"  {'class':38s} {'touches':>8s} {'raw tok':>11s} {'CARRY tokens':>15s} {'%':>6s}")
for k, v in sorted(cls_carry.items(), key=lambda x: -x[1])[:26]:
    print(f'  {k:38s} {cls_n[k]:>8,} {int(cls_raw[k]):>11,} {int(v):>15,} {v*100/TOT:5.1f}%')
print(f"\n  TOTAL {int(TOT):,}")

print()
print('=' * 90)
print('SESSION START-UP TAX  (context pulled in during the first 15 API calls)')
print('=' * 90)
for k, v in startup.most_common(14):
    print(f'  {k:40s} {int(v):>15,} carry tokens')
print(f'\n  median tokens of file content pulled in before call #15: {int(statistics.median(early_read_tok)):,}')
print(f'  mean:   {int(statistics.mean(early_read_tok)):,}')
print(f'  sessions measured: {len(early_read_tok)}')
if first_prod:
    print(f'\n  first non-scratch Write/Edit happens at call #{int(statistics.median(first_prod))} (median), '
          f'#{int(statistics.mean(first_prod))} (mean), over {len(first_prod)} sessions')
print()
print('=' * 90)
print('SESSION LENGTH DISTRIBUTION')
print('=' * 90)
sess_calls.sort()
print(f'  sessions >=3 calls: {len(sess_calls)}')
for q in (10, 25, 50, 75, 90, 99):
    print(f'  p{q:<3} {sess_calls[min(len(sess_calls)*q//100, len(sess_calls)-1)]:>5,} API calls')
print(f'  max {max(sess_calls):,}')
short = [c for c in sess_calls if c < 20]
print(f'  sessions under 20 calls: {len(short)} ({len(short)*100//len(sess_calls)}%) - mostly orientation/handoff overhead')
json.dump(dict(cls_carry={k: int(v) for k, v in cls_carry.items()},
               cls_raw={k: int(v) for k, v in cls_raw.items()}, cls_n=dict(cls_n),
               startup={k: int(v) for k, v in startup.items()}),
          open(os.path.join(OUT, 'agg6.json'), 'w', encoding='utf-8'))
