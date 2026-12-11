"""Pass 2: classify tool calls by outcome, find retry chains, categorise Bash workload."""
import json, os, glob, re, collections

ROOT = os.path.expanduser('~/.claude/projects/C--Users-maddv-Projects-R2-AI')
OUT = os.path.dirname(os.path.abspath(__file__))

ERR = re.compile(r'(?i)(command not found|No such file or directory|^Error:|Traceback \(most recent call last\)|'
                 r'syntax error|SyntaxError|is not recognized as|ParserError|CommandNotFoundException|'
                 r'fatal:|error:|FAILED|AssertionError|exit code [1-9]|Exit code: [1-9]|'
                 r'InputValidationError|String to replace not found|has not been read yet|'
                 r'File has not been read|cannot be found|Permission denied|denied|abort)')
HARDERR = re.compile(r'(?i)(command not found|is not recognized as|No such file or directory|'
                     r'Traceback \(most recent call last\)|SyntaxError|ParserError|'
                     r'String to replace not found|has not been read yet|InputValidationError|'
                     r'pathspec .* did not match|fatal: )')

# Bash workload categories
CATS = [
    ('preflight',      re.compile(r'preflight\.ps1')),
    ('close-block',    re.compile(r'close-block\.ps1')),
    ('board-check',    re.compile(r'board\.ps1')),
    ('brief_check',    re.compile(r'brief_check|precheck')),
    ('pytest',         re.compile(r'\bpytest\b|python -m pytest')),
    ('gh-ci',          re.compile(r'\bgh (run|api|pr|workflow)')),
    ('git-inspect',    re.compile(r'\bgit (log|show|diff|status|ls-tree|ls-files|rev-parse|rev-list|cat-file|blame|merge-base|ls-remote|check-ignore)')),
    ('git-mutate',     re.compile(r'\bgit (add|commit|checkout|restore|reset|push|stash|rm|mv)')),
    ('grep-search',    re.compile(r'\b(grep|rg|git grep|Select-String)\b')),
    ('file-read',      re.compile(r'\b(cat|head|tail|sed -n|Get-Content|type)\b')),
    ('file-write',     re.compile(r'>>|> |tee |Set-Content|Out-File|heredoc|<<')),
    ('hash-count',     re.compile(r'\b(sha256sum|Get-FileHash|wc -|Measure-Object|od -c|xxd)\b')),
    ('python-adhoc',   re.compile(r'python (-c|-m(?! pytest)|\S+\.py)')),
]

bash_cat = collections.Counter(); bash_cat_chars = collections.Counter()
outcome = collections.Counter(); outcome_chars = collections.Counter()
err_by_tool = collections.Counter(); tot_by_tool = collections.Counter()
retry_chains = collections.Counter()   # (tool) -> n calls that were an immediate re-attempt after an error
retry_chars = 0
err_sig = collections.Counter()
per_sess_err = collections.Counter()
per_sess_calls = collections.Counter()
edit_fail = 0
evidence_write = 0; evidence_write_chars = 0
transcript_reads = 0; transcript_read_chars = 0
big_doc_reads = collections.Counter(); big_doc_chars = collections.Counter()
first_n_calls_chars = collections.Counter()   # ordinal -> chars (session ramp-up profile)
sess_order = collections.defaultdict(int)

def res_text(b):
    c = b.get('content')
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return '\n'.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
    return ''

for path in sorted(glob.glob(os.path.join(ROOT, '*.jsonl'))):
    id2tool = {}
    prev_err_tool = None
    prev_err_cmd = None
    for line in open(path, encoding='utf-8', errors='replace'):
        try:
            d = json.loads(line)
        except Exception:
            continue
        sid = d.get('sessionId') or ''
        m = d.get('message')
        if not isinstance(m, dict):
            continue
        c = m.get('content')
        if not isinstance(c, list):
            continue
        for b in c:
            if not isinstance(b, dict):
                continue
            if b.get('type') == 'tool_use':
                name = b.get('name') or '?'
                inp = b.get('input') or {}
                id2tool[b.get('id')] = (name, inp)
                cmd = str(inp.get('command') or '')
                if name in ('Bash', 'PowerShell') and cmd:
                    hit = False
                    for cat, rx in CATS:
                        if rx.search(cmd):
                            bash_cat[cat] += 1
                            hit = True
                            break
                    if not hit:
                        bash_cat['other'] += 1
                if name in ('Write', 'Edit'):
                    fp = str(inp.get('file_path') or '')
                    if 'evidence' in fp or 'assemble' in fp.lower():
                        evidence_write += 1
                        evidence_write_chars += len(json.dumps(inp))
                if name == 'Read':
                    fp = str(inp.get('file_path') or '')
                    if '.claude\\projects' in fp and fp.endswith('.jsonl'):
                        transcript_reads += 1
                # retry detection: same tool, >=60% token overlap with the previous errored call
                if prev_err_tool == name and prev_err_cmd:
                    cur = json.dumps(inp)
                    a = set(re.findall(r'[A-Za-z0-9_./\\-]{3,}', prev_err_cmd))
                    z = set(re.findall(r'[A-Za-z0-9_./\\-]{3,}', cur))
                    if a and len(a & z) / len(a) >= 0.6:
                        retry_chains[name] += 1
                prev_err_tool = None; prev_err_cmd = None
            elif b.get('type') == 'tool_result':
                tu = id2tool.get(b.get('tool_use_id'))
                if not tu:
                    continue
                name, inp = tu
                txt = res_text(b)
                n = len(txt)
                tot_by_tool[name] += 1
                per_sess_calls[sid] += 1
                iserr = bool(b.get('is_error')) or bool(HARDERR.search(txt[:4000]))
                soft = bool(ERR.search(txt[:4000]))
                if iserr:
                    outcome['hard_error'] += 1; outcome_chars['hard_error'] += n
                    err_by_tool[name] += 1
                    per_sess_err[sid] += 1
                    prev_err_tool = name
                    prev_err_cmd = json.dumps(inp)
                    global_retry = HARDERR.search(txt[:4000])
                    if global_retry:
                        err_sig[global_retry.group(0)[:48].lower()] += 1
                    if name == 'Edit':
                        edit_fail += 1
                elif soft:
                    outcome['soft_error'] += 1; outcome_chars['soft_error'] += n
                else:
                    outcome['ok'] += 1; outcome_chars['ok'] += n
                cmd = str(inp.get('command') or '')
                if name in ('Bash', 'PowerShell') and cmd:
                    for cat, rx in CATS:
                        if rx.search(cmd):
                            bash_cat_chars[cat] += n
                            break
                    else:
                        bash_cat_chars['other'] += n
                if name == 'Read':
                    fp = str(inp.get('file_path') or '')
                    if '.claude\\projects' in fp and fp.endswith('.jsonl'):
                        transcript_read_chars += n
                    base = os.path.basename(fp.replace('\\', '/'))
                    big_doc_reads[base] += 1
                    big_doc_chars[base] += n
                sess_order[sid] += 1
                o = sess_order[sid]
                if o <= 60:
                    first_n_calls_chars[o] += n

T = sum(tot_by_tool.values())
print('=' * 78)
print('A. TOOL-CALL OUTCOMES  (all', f'{T:,}', 'tool calls)')
print('=' * 78)
for k in ('ok', 'soft_error', 'hard_error'):
    print(f'  {k:12s} {outcome[k]:>7,} calls  {outcome[k]*100/T:5.1f}%   {outcome_chars[k]:>12,} chars returned')
print()
print('  hard errors by tool:')
for k, v in err_by_tool.most_common(10):
    print(f'    {k:14s} {v:>5,} errors / {tot_by_tool[k]:>6,} calls = {v*100/max(tot_by_tool[k],1):4.1f}%')
print()
print('  most common hard-error signatures:')
for k, v in err_sig.most_common(14):
    print(f'    {v:>5,}x  {k}')
print()
print(f'  immediate retries after an error: {sum(retry_chains.values()):,}  {dict(retry_chains.most_common(6))}')
print(f'  Edit "string not found"/unread failures: {edit_fail:,}')

print()
print('=' * 78)
print('B. WHAT THE 23,878 SHELL CALLS WERE DOING')
print('=' * 78)
tb = sum(bash_cat.values())
print(f'{"category":16s} {"calls":>7s} {"%":>6s} {"chars returned":>15s} {"avg":>8s}')
for k, v in bash_cat.most_common():
    ch = bash_cat_chars[k]
    print(f'  {k:16s} {v:>7,} {v*100/tb:5.1f}% {ch:>15,} {ch//max(v,1):>8,}')

print()
print('=' * 78)
print('C. RE-READING PRIOR SESSIONS AND BIG DOCS')
print('=' * 78)
print(f'  Reads of raw .jsonl transcripts: {transcript_reads:,} calls, {transcript_read_chars:,} chars')
print()
print('  most-read files by total chars pulled into context:')
for k, v in big_doc_chars.most_common(22):
    print(f'    {v:>10,} chars  {big_doc_reads[k]:>4,} reads  {k}')

print()
print('=' * 78)
print('D. SESSION RAMP-UP: chars returned by call ordinal (all sessions summed)')
print('=' * 78)
cum = 0
for o in range(1, 61):
    cum += first_n_calls_chars[o]
    if o in (5, 10, 15, 20, 30, 40, 50, 60):
        print(f'  by call #{o:<3} cumulative tool-result chars across all sessions: {cum:>12,}  (~{cum//4:,} tok)')

json.dump(dict(bash_cat=dict(bash_cat), bash_cat_chars=dict(bash_cat_chars),
               outcome=dict(outcome), err_by_tool=dict(err_by_tool),
               tot_by_tool=dict(tot_by_tool), err_sig=dict(err_sig),
               per_sess_err=dict(per_sess_err), per_sess_calls=dict(per_sess_calls),
               big_doc_chars=dict(big_doc_chars), big_doc_reads=dict(big_doc_reads),
               retry=dict(retry_chains), evidence_write=[evidence_write, evidence_write_chars],
               transcript=[transcript_reads, transcript_read_chars]),
          open(os.path.join(OUT, 'agg2.json'), 'w', encoding='utf-8'))
