"""Pass 8: COUNTERFACTUAL SAVINGS for the four non-split changes.

For each real access in the 28-day corpus, compute what the same access would
have cost under the proposed change, and difference the CARRY (tokens x calls
remaining in the session).  Same carry model and same calibration as pass4.
"""
import json, os, glob, re, collections, statistics

ROOT = os.path.expanduser('~/.claude/projects')
R2 = os.path.join(ROOT, 'C--Users-maddv-Projects-R2-AI')
CPT = 1.855                       # chars per token, calibrated in pass4
def tok(chars): return chars / CPT

BLOCKID = re.compile(r'\b(P\d+[A-Z]*-[A-Z]\d*|W\d-[A-Z]\d*|DEF-\d+|P\d+-[A-Z]\d+)\b')

def res_text(b):
    c = b.get('content')
    if isinstance(c, str): return c
    if isinstance(c, list):
        return '\n'.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
    return json.dumps(c or '')

def walk(path):
    """Yield ordered events for one transcript.

    ('CALL', ctx_tokens) for each distinct API request, and
    ('ITEM', kind, chars, meta) for each content item, in transcript order.
    """
    seen = set()
    id2input = {}
    for line in open(path, encoding='utf-8', errors='replace'):
        try:
            d = json.loads(line)
        except Exception:
            continue
        t = d.get('type'); m = d.get('message')
        if not isinstance(m, dict):
            continue
        if t == 'assistant':
            rid = d.get('requestId') or m.get('id')
            u = m.get('usage') or {}
            if rid and rid not in seen:
                seen.add(rid)
                ctx = (u.get('input_tokens', 0) + u.get('cache_creation_input_tokens', 0)
                       + u.get('cache_read_input_tokens', 0))
                yield ('CALL', ctx)
            c = m.get('content')
            if isinstance(c, list):
                for p in c:
                    if not isinstance(p, dict):
                        continue
                    if p.get('type') == 'tool_use':
                        inp = p.get('input') or {}
                        id2input[p.get('id')] = (p.get('name'), inp)
                        yield ('ITEM', 'tool_use', len(json.dumps(inp)), (p.get('name'), inp))
        elif t == 'user':
            c = m.get('content')
            if isinstance(c, list):
                for p in c:
                    if not isinstance(p, dict):
                        continue
                    if p.get('type') == 'tool_result':
                        name, inp = id2input.get(p.get('tool_use_id'), (None, {}))
                        yield ('ITEM', 'tool_result', len(res_text(p)), (name, inp))
                    elif p.get('type') == 'text':
                        yield ('ITEM', 'user_text', len(p.get('text', '')), (None, {}))
            elif isinstance(c, str):
                yield ('ITEM', 'user_text', len(c), (None, {}))

def session_events(path):
    """Return (events, ncalls) where each ITEM carries calls_remaining."""
    evs = list(walk(path))
    ncalls = sum(1 for e in evs if e[0] == 'CALL')
    out = []
    seen_calls = 0
    call1 = None
    for e in evs:
        if e[0] == 'CALL':
            seen_calls += 1
            if call1 is None:
                call1 = e[1]
        else:
            out.append((e[1], e[2], e[3], max(0, ncalls - seen_calls)))
    return out, ncalls, call1

# ---------------------------------------------------------------- M1 preamble
print('=' * 86)
print('M1. THE PREAMBLE: what a repo actually adds to every single call')
print('=' * 86)
CUTOFF = '2026-08-30'   # recent window: comparable harness version across projects
proj_docs = {
    'C--Users-maddv-Projects-R2-AI':            ('R2-AI',            32770 + 19930),
    'C--Users-maddv-Projects-Nutritional-Program': ('Nutritional',       0 + 2525),
    'C--Users-maddv-AppData-Local-AutomationAI-data-llm-cwd': ('llm-cwd (product)', 0),
    'C--Users-maddv-Lion-s-Legacy-Automation-Website': ('Lions-Legacy',   0 + 144),
}
rows = []
for slug, (label, docbytes) in proj_docs.items():
    d = os.path.join(ROOT, slug)
    c1 = []
    for p in glob.glob(os.path.join(d, '*.jsonl')):
        if os.path.getsize(p) < 2000:
            continue
        mt = __import__('datetime').datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d')
        if mt < CUTOFF:
            continue
        try:
            _, n, first = session_events(p)
        except Exception:
            continue
        if first and n >= 2:
            c1.append(first)
    if c1:
        rows.append((label, docbytes, len(c1), int(statistics.median(c1))))
rows.sort(key=lambda r: -r[1])
print('  %-20s %10s %6s %12s' % ('project', 'doc bytes', 'n', 'median call-1'))
for label, db, n, med in rows:
    print('  %-20s %10s %6d %12s' % (label, f'{db:,}', n, f'{med:,}'))
if len(rows) >= 2:
    hi, lo = rows[0], rows[-1]
    dch = hi[1] - lo[1]
    dtok = hi[3] - lo[3]
    print()
    print('  delta doc bytes : %s' % f'{dch:,}')
    print('  delta call-1 tok: %s' % f'{dtok:,}')
    if dch:
        print('  implied         : %.3f tok per doc char  (naive prose ~0.25)' % (dtok / dch))
        print('  => this repo\'s docs cost ~%s tok on EVERY call' % f'{int(hi[1] * (dtok/dch)):,}')

# --------------------------------------------------- corpus-wide call inventory
files = sorted(glob.glob(os.path.join(R2, '*.jsonl')))
TOTAL_CALLS = 0
sess = []
for p in files:
    try:
        evs, n, c1 = session_events(p)
    except Exception:
        continue
    if n == 0:
        continue
    TOTAL_CALLS += n
    sess.append((os.path.basename(p)[:8], evs, n))
print()
print('  corpus: %d sessions, %s API calls' % (len(sess), f'{TOTAL_CALLS:,}'))

# ---------------------------------------------------------------- M2/M3/M4
PROG = re.compile(r'PROGRESS\.md')
DEC = re.compile(r'docs[/\\]decisions[/\\]')
BRIEF = re.compile(r'docs[/\\]plans[/\\]')
SKILLMD = re.compile(r'skills[/\\]run-block[/\\]SKILL\.md|SKILL\.md')

ROW_VIEW = 2200      # board.ps1 -Row <ID>: that row's own line
OPEN_VIEW = 4200     # board.ps1 -Open: machine fields of the open rows
SECTION = 2800       # section.py: one section + the heading list above it

m2_actual = m2_cf = 0; m2_n = 0
m3_actual = m3_cf = 0; m3_n = 0; m3_exempt = 0
m4_dup = 0; m4_dup_n = 0
m4_asm = m4_asm_cf = 0; m4_asm_n = 0
m5_skill = 0; m5_skill_n = 0
big_prog = []

for sid, evs, n in sess:
    written = collections.Counter()
    brief_seen = 0
    skill_loaded = False
    for kind, chars, meta, rem in evs:
        name, inp = meta
        blob = json.dumps(inp) if inp else ''
        # ---- did this session load the run-block skill?
        if kind == 'tool_use' and name == 'Skill' and 'run-block' in blob:
            skill_loaded = True
        # ---- M2: every access to the board
        if kind == 'tool_result' and PROG.search(blob):
            m2_n += 1
            m2_actual += tok(chars) * rem
            ids = set(BLOCKID.findall(blob))
            view = ROW_VIEW if len(ids) == 1 else OPEN_VIEW
            m2_cf += tok(min(chars, view)) * rem
            if tok(chars) * rem > 1_500_000:
                cmd = (inp.get('command') or inp.get('file_path') or inp.get('pattern') or '')[:70]
                big_prog.append((tok(chars) * rem, chars, cmd))
        # ---- M3: records and other blocks' briefs
        if kind == 'tool_result' and (DEC.search(blob) or BRIEF.search(blob)) and chars > 4000:
            if BRIEF.search(blob) and brief_seen == 0:
                brief_seen = 1
                m3_exempt += 1
                continue
            m3_n += 1
            m3_actual += tok(chars) * rem
            m3_cf += tok(min(chars, SECTION)) * rem
        # ---- M4: whole-file rewrites and scratch analysis scripts
        if kind == 'tool_use' and name == 'Write':
            fp = (inp.get('file_path') or '')
            written[fp] += 1
            if written[fp] > 1:
                m4_dup_n += 1
                m4_dup += tok(chars) * rem * 0.90       # an Edit is ~10% of a rewrite
            low = fp.replace('\\', '/').lower()
            if ('scratchpad' in low or '/temp/' in low) and low.endswith(('.py', '.sh', '.ps1')) and chars > 8000:
                m4_asm_n += 1
                m4_asm += tok(chars) * rem
                m4_asm_cf += tok(3000) * rem
        # ---- M5: re-reading a skill file the Skill tool already loaded
        if kind == 'tool_result' and skill_loaded and 'SKILL.md' in blob and chars > 5000:
            m5_skill_n += 1
            m5_skill += tok(chars) * rem

def line(label, saving, n, note=''):
    print('  %-46s %14s  (%s accesses) %s' % (label, f'{int(saving):,}', f'{n:,}', note))

print()
print('=' * 86)
print('M2. PROGRESS.md -- every access replaced by the smallest sufficient view')
print('=' * 86)
line('actual carry', m2_actual, m2_n)
line('under -Row / -Open views', m2_cf, m2_n)
line('SAVING', m2_actual - m2_cf, m2_n)
print()
print('  worst individual board accesses (carry tokens):')
for c, ch, cmd in sorted(big_prog, reverse=True)[:6]:
    print('    %12s  %6d chars  %s' % (f'{int(c):,}', ch, cmd))

print()
print('=' * 86)
print('M3. RECORDS AND OTHER BLOCKS\' BRIEFS -- read by section instead of whole')
print('=' * 86)
line('actual carry', m3_actual, m3_n, '(%d own-brief reads left at full cost)' % m3_exempt)
line('under section.py', m3_cf, m3_n)
line('SAVING', m3_actual - m3_cf, m3_n)

print()
print('=' * 86)
print('M4. AUTHORED TOOL INPUTS')
print('=' * 86)
line('rewriting a file already written (Edit instead)', m4_dup, m4_dup_n)
line('scratch analysis scripts >8k chars', m4_asm - m4_asm_cf, m4_asm_n)
line('SAVING', (m4_dup) + (m4_asm - m4_asm_cf), m4_dup_n + m4_asm_n)

print()
print('=' * 86)
print('M5. RE-READING A SKILL FILE ALREADY IN CONTEXT')
print('=' * 86)
line('SAVING (cat of SKILL.md after Skill loaded it)', m5_skill, m5_skill_n)
