"""Pass 10: which quality signals have enough signal to detect a regression?

For each session: tool calls, hard errors, retry chains, named trap signatures,
preflight gate failures. Reports the DISTRIBUTION, because an acceptance
threshold needs a baseline mean and spread, not just a total.
"""
import json, os, glob, re, collections, statistics

R2 = os.path.expanduser('~/.claude/projects/C--Users-maddv-Projects-R2-AI')

SIGS = [
    ('grep -i abort (exit 134)',      re.compile(r'\b134\b.*(grep|abort)|grep.*\b134\b', re.I)),
    ('PS && parse error',             re.compile(r"token '&&' is not a valid|&&' is not a valid statement separator", re.I)),
    ('NativeCommandError',            re.compile(r'NativeCommandError', re.I)),
    ('pathspec did not match',        re.compile(r"pathspec '.*' did not match", re.I)),
    ('Edit: string not found',        re.compile(r'string to replace not found|has not been read yet', re.I)),
    ('file not found',                re.compile(r'no such file or directory', re.I)),
    ('command not found / not recog', re.compile(r'command not found|is not recognized as', re.I)),
    ('python traceback',              re.compile(r'traceback \(most recent call last\)', re.I)),
    ('SyntaxError',                   re.compile(r'\bSyntaxError\b')),
    ('MSYS path rewrite',             re.compile(r'C:[/\\]Program Files[/\\]Git[/\\](?!bin|usr|mingw|cmd)', re.I)),
    ('pwsh attempted',                re.compile(r'\bpwsh\b')),
    ('preflight Gate Failed',         re.compile(r'Gate Failed:', re.I)),
    ('board -Check FAIL',             re.compile(r'^FAIL:|-Check.*FAIL', re.I | re.M)),
]

def res_text(b):
    c = b.get('content')
    if isinstance(c, str): return c
    if isinstance(c, list):
        return '\n'.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
    return json.dumps(c or '')

per_sess = []
sig_tot = collections.Counter()
sig_sess = collections.Counter()
tot_calls = tot_err = tot_retry = 0

for path in sorted(glob.glob(os.path.join(R2, '*.jsonl'))):
    id2 = {}
    calls = errs = retries = 0
    last_err_tool = None
    seen_sig = set()
    preflight_runs = 0
    for line in open(path, encoding='utf-8', errors='replace'):
        try: d = json.loads(line)
        except Exception: continue
        t = d.get('type'); m = d.get('message')
        if not isinstance(m, dict): continue
        c = m.get('content')
        if not isinstance(c, list): continue
        for p in c:
            if not isinstance(p, dict): continue
            if p.get('type') == 'tool_use':
                id2[p.get('id')] = p.get('name')
                calls += 1
                blob = json.dumps(p.get('input') or {})
                if 'preflight' in blob: preflight_runs += 1
                if last_err_tool and p.get('name') == last_err_tool:
                    retries += 1
                last_err_tool = None
            elif p.get('type') == 'tool_result':
                txt = res_text(p)
                bad = bool(p.get('is_error'))
                if bad:
                    errs += 1
                    last_err_tool = id2.get(p.get('tool_use_id'))
                for name, rx in SIGS:
                    if rx.search(txt):
                        sig_tot[name] += 1
                        seen_sig.add(name)
    if calls >= 20:
        per_sess.append((os.path.basename(path)[:8], calls, errs, retries,
                         100.0 * errs / calls, 100.0 * retries / calls, preflight_runs))
    for s in seen_sig: sig_sess[s] += 1
    tot_calls += calls; tot_err += errs; tot_retry += retries

print('=' * 84)
print('BASELINE QUALITY SIGNALS  (28 days, sessions with >=20 tool calls)')
print('=' * 84)
print('  sessions measured : %d' % len(per_sess))
print('  tool calls        : %s' % f'{tot_calls:,}')
print('  hard errors       : %s (%.2f per 100 calls)' % (f'{tot_err:,}', 100.0*tot_err/tot_calls))
print('  retry-after-error : %s (%.2f per 100 calls)' % (f'{tot_retry:,}', 100.0*tot_retry/tot_calls))
print()
for label, idx in (('hard errors / 100 calls', 4), ('retries / 100 calls', 5)):
    vals = sorted(r[idx] for r in per_sess)
    n = len(vals)
    mean = statistics.mean(vals); sd = statistics.pstdev(vals)
    print('  %-24s mean %5.2f  sd %5.2f  median %5.2f  p90 %5.2f  max %6.2f' %
          (label, mean, sd, vals[n//2], vals[int(n*0.9)], vals[-1]))
    print('  %-24s => a regression threshold at mean+2sd = %.2f' % ('', mean + 2*sd))
print()
print('=' * 84)
print('NAMED TRAP SIGNATURES -- does each have enough base rate to detect a rise?')
print('=' * 84)
print('  %-34s %8s %10s  %s' % ('signature', 'hits', 'sessions', 'usable as a detector?'))
for name, _ in SIGS:
    h = sig_tot[name]; s = sig_sess[name]
    verdict = 'yes' if h >= 30 else ('weak (rare)' if h > 0 else 'NO - never fired')
    print('  %-34s %8d %10d  %s' % (name, h, s, verdict))
