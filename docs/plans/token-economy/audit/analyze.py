"""Token / context autopsy over R2-AI Claude Code transcripts. Read-only."""
import json, os, glob, hashlib, collections, datetime, sys

ROOT = os.path.expanduser('~/.claude/projects/C--Users-maddv-Projects-R2-AI')
OUT = os.path.dirname(os.path.abspath(__file__))

# ---------- accumulators ----------
sess = {}                      # sid -> dict of totals
tool_bytes = collections.Counter()      # tool name -> chars of result returned
tool_calls = collections.Counter()      # tool name -> count
tool_in_bytes = collections.Counter()   # tool name -> chars of INPUT we wrote
big_results = []               # (chars, sid, tool, preview)
dup = collections.Counter()    # (tool, input-hash) -> times executed  (global)
dup_bytes = collections.Counter()
dup_example = {}
per_sess_dup = collections.Counter()    # sid -> repeated-call chars within one session
seen_in_sess = collections.defaultdict(set)
kind_bytes = collections.Counter()      # content-block kind -> chars
sysreminder_bytes = 0
sysreminder_n = 0
model_tok = collections.Counter()
daily = collections.Counter()
compactions = collections.Counter()
sidechain_tok = collections.Counter()

def blocks(msg):
    c = msg.get('content')
    if isinstance(c, str):
        yield {'type': 'text', 'text': c}
    elif isinstance(c, list):
        for b in c:
            if isinstance(b, dict):
                yield b
            elif isinstance(b, str):
                yield {'type': 'text', 'text': b}

def blen(b):
    t = b.get('type')
    if t == 'text':
        return len(b.get('text') or '')
    if t == 'thinking':
        return len(b.get('thinking') or '')
    if t == 'tool_use':
        return len(json.dumps(b.get('input') or {}))
    if t == 'tool_result':
        c = b.get('content')
        if isinstance(c, str):
            return len(c)
        if isinstance(c, list):
            n = 0
            for x in c:
                if isinstance(x, dict):
                    if x.get('type') == 'text':
                        n += len(x.get('text') or '')
                    elif x.get('type') == 'image':
                        n += len(json.dumps(x.get('source') or {}))
                else:
                    n += len(str(x))
            return n
        return len(json.dumps(c or ''))
    return len(json.dumps(b))

files = sorted(glob.glob(os.path.join(ROOT, '*.jsonl')))
for path in files:
    fid = os.path.basename(path)[:-6]
    id2tool = {}
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        sid = d.get('sessionId') or fid
        s = sess.setdefault(sid, dict(file=fid, cr=0, cc=0, inp=0, out=0, think=0,
                                      calls=0, side_calls=0, ts0=None, ts1=None,
                                      tool_chars=0, txt_chars=0, think_chars=0,
                                      user_chars=0, tool_in_chars=0, models=set(),
                                      compact=0, bytes=0, cwd=d.get('cwd') or ''))
        ts = d.get('timestamp')
        if ts:
            if s['ts0'] is None or ts < s['ts0']:
                s['ts0'] = ts
            if s['ts1'] is None or ts > s['ts1']:
                s['ts1'] = ts
        s['bytes'] += len(line)
        t = d.get('type')
        side = bool(d.get('isSidechain'))

        if t == 'system' and d.get('compactMetadata'):
            s['compact'] += 1
            compactions[sid] += 1

        m = d.get('message')
        if not isinstance(m, dict):
            continue

        if t == 'assistant':
            u = m.get('usage') or {}
            cr = u.get('cache_read_input_tokens', 0) or 0
            cc = u.get('cache_creation_input_tokens', 0) or 0
            ip = u.get('input_tokens', 0) or 0
            op = u.get('output_tokens', 0) or 0
            th = ((u.get('output_tokens_details') or {}).get('thinking_tokens', 0)) or 0
            s['cr'] += cr; s['cc'] += cc; s['inp'] += ip; s['out'] += op; s['think'] += th
            s['calls'] += 1
            if side:
                s['side_calls'] += 1
                sidechain_tok[sid] += cr + cc + ip + op
            mod = m.get('model') or '?'
            s['models'].add(mod)
            model_tok[mod] += cr + cc + ip + op
            if ts:
                daily[ts[:10]] += cr + cc + ip + op
            for b in blocks(m):
                bt = b.get('type')
                n = blen(b)
                kind_bytes['assistant:' + str(bt)] += n
                if bt == 'thinking':
                    s['think_chars'] += n
                elif bt == 'text':
                    s['txt_chars'] += n
                elif bt == 'tool_use':
                    name = b.get('name') or '?'
                    id2tool[b.get('id')] = (name, b.get('input') or {})
                    tool_calls[name] += 1
                    tool_in_bytes[name] += n
                    s['tool_in_chars'] += n
        elif t == 'user':
            for b in blocks(m):
                bt = b.get('type')
                n = blen(b)
                if bt == 'tool_result':
                    tu = id2tool.get(b.get('tool_use_id'))
                    name = tu[0] if tu else 'unknown'
                    tool_bytes[name] += n
                    kind_bytes['tool_result'] += n
                    s['tool_chars'] += n
                    if n > 20000:
                        inp = json.dumps(tu[1])[:200] if tu else ''
                        big_results.append((n, sid, name, inp))
                    if tu:
                        key = (name, hashlib.md5(json.dumps(tu[1], sort_keys=True).encode()).hexdigest())
                        dup[key] += 1
                        dup_bytes[key] += n
                        dup_example.setdefault(key, json.dumps(tu[1])[:220])
                        if key in seen_in_sess[sid]:
                            per_sess_dup[sid] += n
                        seen_in_sess[sid].add(key)
                else:
                    txt = b.get('text') or ''
                    kind_bytes['user:' + str(bt)] += n
                    s['user_chars'] += n
                    c = txt.count('<system-reminder>')
                    if c:
                        sysreminder_n += c
                        i = 0
                        while True:
                            a = txt.find('<system-reminder>', i)
                            if a < 0:
                                break
                            z = txt.find('</system-reminder>', a)
                            z = len(txt) if z < 0 else z
                            sysreminder_bytes += z - a
                            i = z + 1
    seen_in_sess.pop(fid, None)

big_results.sort(reverse=True)
json.dump(dict(
    sessions={k: {**v, 'models': sorted(v['models'])} for k, v in sess.items()},
    tool_bytes=dict(tool_bytes), tool_calls=dict(tool_calls), tool_in_bytes=dict(tool_in_bytes),
    kind_bytes=dict(kind_bytes), model_tok=dict(model_tok), daily=dict(daily),
    sysreminder=[sysreminder_n, sysreminder_bytes],
    big=big_results[:120],
    dup=[[list(k), dup[k], dup_bytes[k], dup_example[k]] for k in dup if dup[k] > 2],
    per_sess_dup=dict(per_sess_dup),
    sidechain=dict(sidechain_tok),
), open(os.path.join(OUT, 'agg.json'), 'w', encoding='utf-8'))

TOT = lambda k: sum(v[k] for v in sess.values())
print('files', len(files), 'sessions', len(sess))
print('billed input (cache_read)   ', f"{TOT('cr'):,}")
print('billed input (cache_create) ', f"{TOT('cc'):,}")
print('billed input (uncached)     ', f"{TOT('inp'):,}")
print('output                      ', f"{TOT('out'):,}  (thinking {TOT('think'):,})")
print('assistant API calls         ', f"{TOT('calls'):,}")
print('sidechain calls             ', f"{TOT('side_calls'):,}")
print()
print('--- context composition, chars ---')
for k, v in kind_bytes.most_common():
    print(f'{k:28s} {v:>14,}')
print()
print('--- tool result chars, top 18 ---')
for k, v in tool_bytes.most_common(18):
    print(f'{k:22s} {v:>13,} chars  {tool_calls[k]:>6,} calls  avg {v//max(tool_calls[k],1):>8,}')
