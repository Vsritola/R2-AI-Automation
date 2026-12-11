import json, os, collections
OUT = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(OUT, 'agg.json'), encoding='utf-8'))
S = A['sessions']

def f(n): return f'{n:,}'
tot = lambda k: sum(v[k] for v in S.values())
billed = lambda v: v['cr'] + v['cc'] + v['inp']
TB = tot('cr') + tot('cc') + tot('inp')

print('=' * 78)
print('1. THE SHAPE OF THE BILL')
print('=' * 78)
print(f"total billed input tokens : {f(TB)}")
print(f"total output tokens       : {f(tot('out'))}")
print(f"API calls                 : {f(tot('calls'))}")
print(f"AVG CONTEXT PER CALL      : {f(TB // tot('calls'))} tokens")
print(f"avg output per call       : {f(tot('out') // tot('calls'))} tokens")
print(f"thinking share of output  : {tot('think') * 100 // tot('out')}%")
print(f"cache hit rate            : {tot('cr') * 100 // TB}%  (cache_create {tot('cc')*100/TB:.1f}%)")

# marginal cost of one tool call at a given context depth
print()
print('Interpretation: every tool call re-bills the whole context.')
print(f"  one extra tool call at 237k ctx  = ~237,000 billed input tokens")
print(f"  a 30-call detour                 = ~7.1M billed input tokens")

print()
print('=' * 78)
print('2. WHERE THE CONTEXT CONTENT COMES FROM (chars written into context)')
print('=' * 78)
kb = A['kind_bytes']
tc = sum(kb.values())
for k, v in sorted(kb.items(), key=lambda x: -x[1]):
    print(f'  {k:24s} {v:>13,}  {v*100/tc:5.1f}%')
print(f'  {"TOTAL":24s} {tc:>13,}')
print()
print('  tool INPUTS we authored (assistant:tool_use), by tool:')
for k, v in sorted(A['tool_in_bytes'].items(), key=lambda x: -x[1])[:8]:
    print(f'    {k:20s} {v:>12,} chars  over {A["tool_calls"].get(k,0):>6,} calls  avg {v//max(A["tool_calls"].get(k,1),1):>7,}')

print()
print('=' * 78)
print('3. PER-SESSION DISTRIBUTION')
print('=' * 78)
rows = sorted(S.items(), key=lambda x: -billed(x[1]))
print(f'{"session":10s} {"date":11s} {"billed_in":>14s} {"calls":>6s} {"avgctx":>8s} {"toolchars":>10s} {"cmpct":>5s}')
for sid, v in rows[:20]:
    d = (v['ts0'] or '')[:10]
    print(f'{sid[:8]:10s} {d:11s} {billed(v):>14,} {v["calls"]:>6,} {billed(v)//max(v["calls"],1):>8,} {v["tool_chars"]:>10,} {v["compact"]:>5}')
b = [billed(v) for v in S.values()]
b.sort(reverse=True)
print()
print(f'  top 10 sessions  = {sum(b[:10])*100//TB}% of all billed input')
print(f'  top 25 sessions  = {sum(b[:25])*100//TB}% of all billed input')
print(f'  top 50 sessions  = {sum(b[:50])*100//TB}% of all billed input')
print(f'  median session   = {b[len(b)//2]:,} billed input tokens')
deep = [v for v in S.values() if v['calls'] > 20 and billed(v)//max(v['calls'],1) > 300000]
print(f'  sessions averaging >300k ctx/call: {len(deep)} of {len(S)}  '
      f'consuming {sum(billed(v) for v in deep)*100//TB}% of the bill')

print()
print('=' * 78)
print('4. COMPACTION / CONTEXT-EXHAUSTION')
print('=' * 78)
cm = [(v['compact'], sid, billed(v), v['calls']) for sid, v in S.items() if v['compact']]
cm.sort(reverse=True)
print(f'sessions that compacted: {len(cm)} of {len(S)}')
print(f'total compaction events: {sum(c for c, _, _, _ in cm)}')
print(f'billed input in compacting sessions: {sum(x[2] for x in cm):,} = {sum(x[2] for x in cm)*100//TB}% of all')
for c, sid, bl, ca in cm[:12]:
    print(f'  {sid[:8]}  compactions={c:<3} billed={bl:>13,} calls={ca}')

print()
print('=' * 78)
print('5. REPEATED IDENTICAL TOOL CALLS (same tool, byte-identical input)')
print('=' * 78)
dups = sorted(A['dup'], key=lambda r: -r[2])
waste = sum(r[2] - r[2] // r[1] for r in A['dup'])
print(f'distinct call-signatures run >2x : {len(dups):,}')
print(f'chars returned by them           : {sum(r[2] for r in A["dup"]):,}')
print(f'chars that were re-runs (waste)  : {waste:,}')
print(f'within-session repeats           : {sum(A["per_sess_dup"].values()):,} chars')
print()
print('worst repeated calls by returned chars:')
for (tool, h), n, ch, ex in dups[:18]:
    ex = ex.replace('\\n', ' ')[:110]
    print(f'  {n:>4}x {tool:<12} {ch:>9,} chars  {ex}')

print()
print('=' * 78)
print('6. SINGLE LARGEST TOOL RESULTS')
print('=' * 78)
for n, sid, tool, inp in A['big'][:25]:
    inp = inp.replace('\\n', ' ')[:105]
    print(f'  {n:>9,} chars ~{n//4:>7,} tok  {tool:<10} {sid[:8]}  {inp}')

print()
print('=' * 78)
print('7. MODELS')
print('=' * 78)
for k, v in sorted(A['model_tok'].items(), key=lambda x: -x[1]):
    print(f'  {k:34s} {v:>16,}  {v*100//max(sum(A["model_tok"].values()),1)}%')

print()
print('=' * 78)
print('8. SYSTEM REMINDERS')
print('=' * 78)
n, by = A['sysreminder']
print(f'  {n:,} system-reminder blocks, {by:,} chars (~{by//4:,} tokens) of transcript text')

print()
print('=' * 78)
print('9. DAILY BURN (top 15 days)')
print('=' * 78)
for d, v in sorted(A['daily'].items(), key=lambda x: -x[1])[:15]:
    print(f'  {d}  {v:>15,}')
print(f'  days active: {len(A["daily"])}')
