"""Pass 9: refinements to pass8.

M3 -- exempt EVERY read of the session's own brief (by path), not just the first.
M4 -- split scratch scripts into evidence assemblers (a tool would replace them)
      and other analysis (a separate session would carry them).
"""
import json, os, glob, re, collections

R2 = os.path.expanduser('~/.claude/projects/C--Users-maddv-Projects-R2-AI')
CPT = 1.855
def tok(c): return c / CPT

DEC = re.compile(r'docs[/\\]decisions[/\\]')
BRIEF = re.compile(r'docs[/\\]plans[/\\]')
BRIEFPATH = re.compile(r'docs[/\\]plans[/\\][\w.-]+[/\\]([\w.-]+)\.md')
ASSEMBLER = re.compile(r'assemble|evidence|/ev[-_]|\bev\d', re.I)
SECTION = 2800

def res_text(b):
    c = b.get('content')
    if isinstance(c, str): return c
    if isinstance(c, list):
        return '\n'.join(x.get('text','') for x in c if isinstance(x, dict) and x.get('type') == 'text')
    return json.dumps(c or '')

def session_events(path):
    seen = set(); id2 = {}; evs = []
    for line in open(path, encoding='utf-8', errors='replace'):
        try: d = json.loads(line)
        except Exception: continue
        t = d.get('type'); m = d.get('message')
        if not isinstance(m, dict): continue
        if t == 'assistant':
            rid = d.get('requestId') or m.get('id')
            if rid and rid not in seen:
                seen.add(rid); evs.append(('CALL', 0, None))
            c = m.get('content')
            if isinstance(c, list):
                for p in c:
                    if isinstance(p, dict) and p.get('type') == 'tool_use':
                        inp = p.get('input') or {}
                        id2[p.get('id')] = (p.get('name'), inp)
                        evs.append(('tool_use', len(json.dumps(inp)), (p.get('name'), inp)))
        elif t == 'user':
            c = m.get('content')
            if isinstance(c, list):
                for p in c:
                    if isinstance(p, dict) and p.get('type') == 'tool_result':
                        nm, inp = id2.get(p.get('tool_use_id'), (None, {}))
                        evs.append(('tool_result', len(res_text(p)), (nm, inp)))
    n = sum(1 for e in evs if e[0] == 'CALL')
    out = []; seen_c = 0
    for k, sz, meta in evs:
        if k == 'CALL': seen_c += 1
        else: out.append((k, sz, meta, max(0, n - seen_c)))
    return out, n

m3_a = m3_c = 0; m3_n = 0; own_n = 0; own_carry = 0
asm_a = asm_c = 0; asm_n = 0
oth_a = oth_n = 0
dec_a = dec_c = dec_n = 0
bri_a = bri_c = bri_n = 0

for path in sorted(glob.glob(os.path.join(R2, '*.jsonl'))):
    try: evs, n = session_events(path)
    except Exception: continue
    if n == 0: continue
    # own brief = the brief path this session touched most often
    counts = collections.Counter()
    for k, sz, meta, rem in evs:
        blob = json.dumps(meta[1]) if meta and meta[1] else ''
        mm = BRIEFPATH.search(blob)
        if mm: counts[mm.group(1)] += 1
    own = counts.most_common(1)[0][0] if counts else None
    for k, sz, meta, rem in evs:
        name, inp = meta if meta else (None, {})
        blob = json.dumps(inp) if inp else ''
        if k == 'tool_result' and sz > 4000 and (DEC.search(blob) or BRIEF.search(blob)):
            mm = BRIEFPATH.search(blob)
            if mm and own and mm.group(1) == own:
                own_n += 1; own_carry += tok(sz) * rem
                continue
            m3_n += 1
            m3_a += tok(sz) * rem
            m3_c += tok(min(sz, SECTION)) * rem
            if DEC.search(blob):
                dec_n += 1; dec_a += tok(sz)*rem; dec_c += tok(min(sz, SECTION))*rem
            else:
                bri_n += 1; bri_a += tok(sz)*rem; bri_c += tok(min(sz, SECTION))*rem
        if k == 'tool_use' and name == 'Write':
            fp = (inp.get('file_path') or '').replace('\\', '/').lower()
            if ('scratchpad' in fp or '/temp/' in fp) and fp.endswith(('.py', '.sh', '.ps1')) and sz > 8000:
                if ASSEMBLER.search(fp):
                    asm_n += 1; asm_a += tok(sz) * rem; asm_c += tok(3000) * rem
                else:
                    oth_n += 1; oth_a += tok(sz) * rem

def L(lbl, v, n=None):
    print('  %-52s %14s%s' % (lbl, f'{int(v):,}', '' if n is None else '  (%d)' % n))

print('=' * 86)
print('M3 (refined). Records and OTHER blocks\' briefs, read by section')
print('=' * 86)
L('own-brief reads left at full cost', own_carry, own_n)
L('actual carry, everything else', m3_a, m3_n)
L('under section.py', m3_c, m3_n)
L('SAVING', m3_a - m3_c, m3_n)
print()
L('  of which decision records', dec_a - dec_c, dec_n)
L('  of which other blocks\' briefs', bri_a - bri_c, bri_n)

print()
print('=' * 86)
print('M4 (refined). Scratch scripts over 8k chars')
print('=' * 86)
L('evidence assemblers: actual', asm_a, asm_n)
L('evidence assemblers: under a spec-driven tool', asm_c, asm_n)
L('SAVING (assembler tool)', asm_a - asm_c, asm_n)
print()
L('other analysis scripts: carry if left in-session', oth_a, oth_n)
L('  ^ saving if that work moves to its own session', oth_a, oth_n)
