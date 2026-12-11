"""Pass 4: CARRY COST. Content entering context at call j is re-billed on every later call.
carry_cost(item) = tokens(item) x (api_calls_remaining_in_session).
This is the true 'what did it cost me' metric."""
import json, os, glob, re, collections, statistics

ROOT = os.path.expanduser('~/.claude/projects/C--Users-maddv-Projects-R2-AI')
OUT = os.path.dirname(os.path.abspath(__file__))

CATS = [
    ('preflight',   re.compile(r'preflight\.ps1')),
    ('close-block', re.compile(r'close-block\.ps1')),
    ('board-check', re.compile(r'board\.ps1')),
    ('brief/precheck', re.compile(r'brief_check|precheck')),
    ('pytest',      re.compile(r'\bpytest\b')),
    ('gh-ci',       re.compile(r'\bgh (run|api|pr|workflow)')),
    ('git-inspect', re.compile(r'\bgit (log|show|diff|status|ls-tree|ls-files|rev-parse|rev-list|cat-file|blame|merge-base|ls-remote|check-ignore)')),
    ('git-mutate',  re.compile(r'\bgit (add|commit|checkout|restore|reset|push|stash)')),
    ('search',      re.compile(r'\b(grep|rg|Select-String)\b')),
    ('cat/head/sed',re.compile(r'\b(cat|head|tail|sed -n|Get-Content)\b')),
    ('hash/count',  re.compile(r'\b(sha256sum|Get-FileHash|wc -|Measure-Object)\b')),
    ('python-adhoc',re.compile(r'python (-c|-m(?! pytest)|\S+\.py)')),
]
def bcat(cmd):
    for c, rx in CATS:
        if rx.search(cmd):
            return c
    return 'shell-other'

def res_text(b):
    c = b.get('content')
    if isinstance(c, str): return c
    if isinstance(c, list):
        return '\n'.join(x.get('text','') for x in c if isinstance(x,dict) and x.get('type')=='text')
    return json.dumps(c or '')

CPT = 1.855   # calibrated: measured 0.539 tok/char on this corpus (JSON/code/paths, not prose)
carry = collections.Counter()        # category -> carry tokens
occur = collections.Counter()        # category -> n items
raw   = collections.Counter()        # category -> raw tokens (no carry multiplier)
items = []                           # (carry, cat, sid, label)
sess_preamble = {}                   # sid -> (call1_ctx, n_calls)
file_carry = collections.Counter()   # filename -> carry tokens
file_occ   = collections.Counter()
calib_num = 0; calib_den = 0

for path in sorted(glob.glob(os.path.join(ROOT, '*.jsonl'))):
    fid = os.path.basename(path)[:-6]
    # ---- ordered event stream for this file
    ev = []           # (kind, size_chars, cat, label)  interleaved with ('CALL',ctx)
    seen_req = set(); call1 = None; ncalls = 0
    id2tool = {}
    content_chars = 0; maxctx = 0
    for line in open(path, encoding='utf-8', errors='replace'):
        try: d = json.loads(line)
        except Exception: continue
        t = d.get('type'); m = d.get('message')
        if t == 'assistant' and isinstance(m, dict):
            rid = d.get('requestId') or m.get('id')
            if rid and rid not in seen_req:
                seen_req.add(rid)
                u = m.get('usage') or {}
                ctx = (u.get('cache_read_input_tokens',0) or 0) + (u.get('cache_creation_input_tokens',0) or 0) + (u.get('input_tokens',0) or 0)
                if call1 is None: call1 = ctx
                maxctx = max(maxctx, ctx)
                ncalls += 1
                ev.append(('CALL', 0, '', ''))
            c = m.get('content')
            if isinstance(c, list):
                for b in c:
                    if not isinstance(b, dict): continue
                    bt = b.get('type')
                    if bt == 'thinking':
                        n = len(b.get('thinking') or ''); content_chars += n
                        ev.append(('C', n, 'assistant:thinking', ''))
                    elif bt == 'text':
                        n = len(b.get('text') or ''); content_chars += n
                        ev.append(('C', n, 'assistant:text', ''))
                    elif bt == 'tool_use':
                        name = b.get('name') or '?'; inp = b.get('input') or {}
                        id2tool[b.get('id')] = (name, inp)
                        n = len(json.dumps(inp)); content_chars += n
                        if name in ('Write','Edit'):
                            lab = os.path.basename(str(inp.get('file_path','')).replace('\\','/'))
                            ev.append(('C', n, f'toolINPUT:{name}', lab))
                        elif name in ('Bash','PowerShell'):
                            ev.append(('C', n, 'toolINPUT:shell-script', bcat(str(inp.get('command','')))))
                        else:
                            ev.append(('C', n, f'toolINPUT:{name}', ''))
            continue
        if t == 'user' and isinstance(m, dict):
            c = m.get('content')
            if isinstance(c, str):
                content_chars += len(c); ev.append(('C', len(c), 'user:text', '')); continue
            if not isinstance(c, list): continue
            for b in c:
                if not isinstance(b, dict): continue
                if b.get('type') == 'tool_result':
                    tu = id2tool.get(b.get('tool_use_id'))
                    name = tu[0] if tu else 'unknown'; inp = tu[1] if tu else {}
                    n = len(res_text(b)); content_chars += n
                    if name in ('Bash','PowerShell'):
                        cat = 'shell:' + bcat(str(inp.get('command','')))
                        lab = str(inp.get('command',''))[:70].replace('\n',' ')
                    elif name == 'Read':
                        cat = 'Read'
                        lab = os.path.basename(str(inp.get('file_path','')).replace('\\','/'))
                    else:
                        cat = 'tool:' + name; lab = ''
                    ev.append(('C', n, cat, lab))
                else:
                    n = len(b.get('text') or ''); content_chars += n
                    ev.append(('C', n, 'user:text', ''))
    if not ncalls: continue
    sess_preamble[fid] = (call1 or 0, ncalls)
    if content_chars > 5000 and maxctx:
        calib_num += maxctx - (call1 or 0); calib_den += content_chars
    # ---- walk, assigning carry
    done = 0
    for kind, n, cat, lab in ev:
        if kind == 'CALL':
            done += 1
            continue
        remaining = ncalls - done
        if remaining <= 0: continue
        tk = n / CPT
        carry[cat] += tk * remaining
        raw[cat] += tk
        occur[cat] += 1
        if cat == 'Read' and lab:
            file_carry[lab] += tk * remaining; file_occ[lab] += 1
        if tk * remaining > 4_000_000:
            items.append((tk * remaining, cat, fid[:8], lab[:70], int(tk), remaining))

if calib_den:
    print(f'[calibration] observed context growth / content chars = {calib_num/calib_den:.3f} tok/char '
          f'(assumed 1/{CPT} = {1/CPT:.3f})\n')

TOTCARRY = sum(carry.values())
PRE = sum(c1 * n for c1, n in sess_preamble.values())
print('=' * 84)
print('CARRY COST: what each kind of content cost across all its re-reads')
print('=' * 84)
print(f'{"category":26s} {"items":>7s} {"raw tok":>12s} {"CARRY tokens":>15s} {"% carry":>8s} {"avg mult":>8s}')
for k, v in sorted(carry.items(), key=lambda x: -x[1])[:26]:
    print(f'  {k:26s} {occur[k]:>7,} {int(raw[k]):>12,} {int(v):>15,} {v*100/TOTCARRY:7.1f}% {v/max(raw[k],1):8.0f}x')
print(f'  {"TOTAL content carry":26s} {"":>7s} {int(sum(raw.values())):>12,} {int(TOTCARRY):>15,}')
print()
print('=' * 84)
print('THE PREAMBLE TAX: fixed session-open context, re-billed on every call')
print('=' * 84)
c1s = [c for c, n in sess_preamble.values() if c]
print(f'  median call-1 context (system prompt + CLAUDE.md + MEMORY.md + tools + hooks): {int(statistics.median(c1s)):,} tok')
print(f'  mean call-1 context: {int(statistics.mean(c1s)):,} tok')
print(f'  sessions: {len(sess_preamble):,}   total API calls: {sum(n for _, n in sess_preamble.values()):,}')
print(f'  PREAMBLE RE-BILLED TOTAL = {PRE:,} tokens')
print()
json.dump(dict(carry={k: int(v) for k, v in carry.items()}, raw={k: int(v) for k, v in raw.items()},
               occur=dict(occur), preamble=PRE, call1_median=int(statistics.median(c1s)),
               file_carry={k: int(v) for k, v in file_carry.most_common(60)},
               file_occ=dict(file_occ.most_common(60)),
               items=sorted(items, reverse=True)[:60]),
          open(os.path.join(OUT, 'agg4.json'), 'w', encoding='utf-8'))

print('=' * 84)
print('SINGLE MOST EXPENSIVE FILES PULLED INTO CONTEXT (by carry cost of Read calls)')
print('=' * 84)
for k, v in file_carry.most_common(20):
    print(f'  {int(v):>13,} carry-tok  {file_occ[k]:>4} reads  {k}')
print()
print('=' * 84)
print('SINGLE MOST EXPENSIVE INDIVIDUAL ITEMS (>2M carry tokens each)')
print('=' * 84)
for v, cat, sid, lab, tk, rem in sorted(items, reverse=True)[:28]:
    print(f'  {int(v):>12,}  = {tk:>7,} tok x {rem:>4} later calls  [{cat}] {sid} {lab}')
