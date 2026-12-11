"""Pass 3: CORRECTED billing - dedupe usage by requestId (usage is logged per content block)."""
import json, os, glob, collections

ROOT = os.path.expanduser('~/.claude/projects/C--Users-maddv-Projects-R2-AI')
OUT = os.path.dirname(os.path.abspath(__file__))

sess = {}
model_tok = collections.Counter()
daily = collections.Counter()
ctx_hist = collections.Counter()      # context-depth bucket -> billed tokens
ctx_calls = collections.Counter()     # context-depth bucket -> api calls
depth_by_ordinal = collections.defaultdict(list)   # call ordinal in session -> list of ctx sizes

for path in sorted(glob.glob(os.path.join(ROOT, '*.jsonl'))):
    fid = os.path.basename(path)[:-6]
    seen_req = set()
    for line in open(path, encoding='utf-8', errors='replace'):
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get('type') != 'assistant':
            continue
        m = d.get('message') or {}
        rid = d.get('requestId') or m.get('id')
        if not rid or rid in seen_req:
            continue
        seen_req.add(rid)
        sid = d.get('sessionId') or fid
        s = sess.setdefault(sid, dict(cr=0, cc=0, inp=0, out=0, think=0, calls=0,
                                      ts0=None, ts1=None, models=set(), maxctx=0))
        u = m.get('usage') or {}
        cr = u.get('cache_read_input_tokens', 0) or 0
        cc = u.get('cache_creation_input_tokens', 0) or 0
        ip = u.get('input_tokens', 0) or 0
        op = u.get('output_tokens', 0) or 0
        th = ((u.get('output_tokens_details') or {}).get('thinking_tokens', 0)) or 0
        ctx = cr + cc + ip
        s['cr'] += cr; s['cc'] += cc; s['inp'] += ip; s['out'] += op; s['think'] += th
        s['calls'] += 1
        s['maxctx'] = max(s['maxctx'], ctx)
        s['models'].add(m.get('model') or '?')
        ts = d.get('timestamp')
        if ts:
            if s['ts0'] is None or ts < s['ts0']: s['ts0'] = ts
            if s['ts1'] is None or ts > s['ts1']: s['ts1'] = ts
            daily[ts[:10]] += ctx + op
        model_tok[m.get('model') or '?'] += ctx + op
        bucket = min(ctx // 50000, 11)
        ctx_hist[bucket] += ctx
        ctx_calls[bucket] += 1
        depth_by_ordinal[min(s['calls'], 400)].append(ctx)

tot = lambda k: sum(v[k] for v in sess.values())
billed = lambda v: v['cr'] + v['cc'] + v['inp']
TB = tot('cr') + tot('cc') + tot('inp')
C = tot('calls')

print('=' * 78)
print('CORRECTED BILLING (deduped by requestId)')
print('=' * 78)
print(f'sessions                  : {len(sess):,}')
print(f'real API calls            : {C:,}')
print(f'billed input tokens       : {TB:,}')
print(f'  cache_read              : {tot("cr"):,}  ({tot("cr")*100//TB}%)')
print(f'  cache_creation          : {tot("cc"):,}  ({tot("cc")*100/TB:.1f}%)')
print(f'  uncached                : {tot("inp"):,}')
print(f'output tokens             : {tot("out"):,}   (thinking {tot("think"):,} = {tot("think")*100//tot("out")}%)')
print(f'AVG CONTEXT PER API CALL  : {TB//C:,} tokens')
print(f'avg output per API call   : {tot("out")//C:,} tokens')
print(f'input:output ratio        : {TB//tot("out")}:1')

print()
print('CONTEXT-DEPTH HISTOGRAM  (how deep the context was when each call was billed)')
print(f'{"depth":>14s} {"calls":>8s} {"% calls":>8s} {"billed tokens":>16s} {"% of bill":>10s}')
for b in range(12):
    lo = b * 50
    lab = f'{lo}-{lo+50}k' if b < 11 else '550k+'
    if ctx_calls[b]:
        print(f'{lab:>14s} {ctx_calls[b]:>8,} {ctx_calls[b]*100/C:7.1f}% {ctx_hist[b]:>16,} {ctx_hist[b]*100/TB:9.1f}%')
over = sum(ctx_hist[b] for b in range(4, 12))
overc = sum(ctx_calls[b] for b in range(4, 12))
print(f'\n  calls made at >200k context: {overc:,} ({overc*100/C:.1f}% of calls) '
      f'= {over:,} tokens ({over*100/TB:.1f}% of the entire bill)')

print()
print('DEPTH BY POSITION IN SESSION (median context at the Nth call of a session)')
import statistics
for o in (1, 5, 10, 25, 50, 75, 100, 150, 200, 300, 400):
    v = depth_by_ordinal.get(o)
    if v:
        print(f'  call #{o:<4} n={len(v):>4}  median ctx {int(statistics.median(v)):>9,}  max {max(v):>9,}')

print()
print('PER-SESSION (corrected), top 15')
rows = sorted(sess.items(), key=lambda x: -billed(x[1]))
print(f'{"session":10s} {"date":11s} {"billed_in":>13s} {"calls":>6s} {"avgctx":>8s} {"maxctx":>8s} {"out":>9s}')
for sid, v in rows[:15]:
    print(f'{sid[:8]:10s} {(v["ts0"] or "")[:10]:11s} {billed(v):>13,} {v["calls"]:>6,} '
          f'{billed(v)//max(v["calls"],1):>8,} {v["maxctx"]:>8,} {v["out"]:>9,}')
b = sorted((billed(v) for v in sess.values()), reverse=True)
print(f'\n  top 10 sessions = {sum(b[:10])*100//TB}% | top 25 = {sum(b[:25])*100//TB}% | top 50 = {sum(b[:50])*100//TB}%')
print(f'  median session  = {b[len(b)//2]:,} billed input tokens')
print(f'  mean session    = {TB//len(sess):,}')

print()
print('MODELS (corrected)')
MT = sum(model_tok.values())
for k, v in sorted(model_tok.items(), key=lambda x: -x[1]):
    print(f'  {k:30s} {v:>15,}  {v*100/MT:5.1f}%')

print()
print('DAILY (corrected), top 12')
for dd, v in sorted(daily.items(), key=lambda x: -x[1])[:12]:
    print(f'  {dd}  {v:>13,}')
print(f'  active days: {len(daily)}   mean/day: {sum(daily.values())//len(daily):,}')

json.dump(dict(sessions={k: {**v, 'models': sorted(v['models'])} for k, v in sess.items()},
               ctx_hist=dict(ctx_hist), ctx_calls=dict(ctx_calls),
               model_tok=dict(model_tok), daily=dict(daily), TB=TB, C=C,
               out=tot('out'), think=tot('think')),
          open(os.path.join(OUT, 'agg3.json'), 'w', encoding='utf-8'))
