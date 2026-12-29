# 12/29 あなた「押し 3回目以上は結構いいと思う。H1 の TL だけ × 押し 3回目以上 × もう一個（H4 の波など）で何かないか」→ keep2a（開きが広いを外した後）で読むだけ。
import json, numpy as np
R = '/home/user/trade-app/research/studies/entry_review/results/full20'
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}; H = json.load(open(f'{R}/h1state.json'))
E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
for e in E: e['hs'] = H.get(f"{e['te']},{e['v']}", {})
TLk = lambda s: s.startswith('推進TL')
isT = lambda e: all(TLk(k) for k in e['hk'].split('・')) and {k.split()[-1] for k in e['hk'].split('・')} == {'H1'}
P3 = [e for e in E if isT(e) and e['ma'].get('x') and (e['ma'].get('pba') or 0) >= 3]
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
wv = lambda tf, m=4: lambda e: (lambda s: '数えなし' if not s else f"{s['n']}波" if s['n'] <= m else f'{m+1}波以上')((e['lab'].get(tf) or {}).get('own'))
def q(key, src, labs):
    v = sorted(x for x in (src(e).get(key) for e in P3) if x is not None); c = np.percentile(v, [33.3, 66.7])
    return lambda e: (lambda x: '—' if x is None else labs[0] if x < c[0] else labs[1] if x < c[1] else labs[2])(src(e).get(key))
F = {'H1 の押し（3回目・4回目以上）': lambda e: '3回目' if e['ma']['pba'] == 3 else '4回目以上', 'H4 の波': wv('H4'), '日足の波': wv('D1'), '週足の波': wv('W1'),
     'H1 の MA の位置': lambda e: e['ma'].get('pos') or '—', 'クロスからの時間': q('hx', lambda e: e['hs'], ('短い', '中', '長い')),
     'クロスからの走り': q('run', lambda e: e['hs'], ('小さい', '中', '大きい')), '20 と 75 の開き（狭い・中だけ残っている）': q('gap', lambda e: e['hs'], ('狭い', '中', '広め')),
     '線を割った深さ': q('brk', lambda e: e['f'], ('浅い', '中', '深い')), '入り方': lambda e: e['trig'].replace('M15 ', '')}
out = [f'# H1 の TL だけ × H1 の押し 3回目以上（開きが広いを外した後）{len(P3)} 件', '', f'全体：{cell(P3)}　（参考：開きが広いを外した後の全部 {cell(E)}）', '']
for n, f in F.items():
    out += [f'## {n}', '', '| | 2R |', '|---|---|'] + [f'| {k} | {cell([e for e in P3 if f(e) == k])} |' for k in sorted({f(e) for e in P3})] + ['']
h4 = wv('H4'); d1 = wv('D1')
out += ['## 4H の波 × 日足の波', '', '| 4H＼日足 | 1・2波 | 3・4波 | 5波以上 |', '|---|---|---|---|']
dg = lambda e: (lambda s: '—' if not s else '1・2波' if s['n'] <= 2 else '3・4波' if s['n'] <= 4 else '5波以上')((e['lab'].get('D1') or {}).get('own'))
for k in ('1波', '2波', '3波', '4波', '5波以上'): out.append(f'| {k} | ' + ' | '.join(cell([e for e in P3 if h4(e) == k and dg(e) == d]) for d in ('1・2波', '3・4波', '5波以上')) + ' |')
open(f'{R}/tlp3.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
