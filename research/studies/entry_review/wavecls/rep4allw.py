"""1/2 あなた「件数が少ないなら、H4 の 4 波だけでなく他の波も合わせてもいいかも。たまたまを引くのは怖い」: 土台と同じ切り（H1 7 波以上・H1 の TL だけの H1 5 波以降・開き 3 以上を消す、
同じ足・同じ向きは 1 件）を H4 の全部の波に当てて、D（日足 1〜2 波）＋M（H1 の MA ok）を波ごとに。スプ込み 2R、1 回あたり R、前半 / 後半、プラスの年。読むだけ。"""
import json, runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4ma.py')
g = G
while 'ALL' not in g: g = g['G']
ALL, h4n, P, r, yr = g['ALL'], g['h4n'], g['P'], G['r'], G['yr']
st, basis, n = G['st'], G['basis'], G['n']
MA = {}
for s, w, c, ho in P:
    for k, q in json.load(open(f'results/{w}/h1ma.json')).items(): MA[(s, k)] = q
ev = lambda L: 3 * r(L) / 100 - 1
def keep(e):
    k = n(e)
    if k and k >= 7: return False
    if basis(e) == 'TL H1 だけ' and k and k >= 5: return False
    q = st(e) or {}
    if q.get('gap') is not None and q['gap'] >= 3: return False
    return e['dup'] == 1
dn = lambda e: ((e['lab'].get('D1') or {}).get('own') or {}).get('n')
D = lambda e: dn(e) in (1, 2); M = lambda e: bool((MA.get((e['_s'], f"{e['te']},{e['v']}")) or {}).get('ok'))
def row(t, L):
    if not L: return f'| {t} | 0 | — | — | — |'
    Y = collections.defaultdict(list)
    for e in L: Y[yr(e['te'])].append(e)
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    f = lambda X: f"{r(X):.0f}" if len(X) >= 30 else '—'
    return f"| {t} | {len(L)} | {r(L):.1f}%・{ev(L):+.2f}R | {f(h)} / {f(k)}% | {sum(1 for y in Y if ev(Y[y]) > 0)} / {len(Y)} |"
W = [f'押し {x}波' for x in (2, 4, 6)] + ['押し 8波以上'] + [f'推進 {x}波' for x in (1, 3, 5, 7)] + ['推進 8波以上']
K = [e for e in ALL if keep(e)]
out = ['# H4 の全部の波：土台の切り ＋ D（日足 1〜2 波）＋ M（H1 の MA ok）（11 通貨、1/2）', '', '| H4 の波 | 土台の切りだけ | | | | D＋M | | | |', '|---|---|---|---|---|---|---|---|---|',
       '| | 件数 | 2R・1 回あたり | 前半 / 後半 | プラスの年 | 件数 | 2R・1 回あたり | 前半 / 後半 | プラスの年 |']
for w in W:
    L = [e for e in K if h4n(e) == w]; X = [e for e in L if D(e) and M(e)]
    out.append(row(w, L)[:-1] + row('', X)[2:])
for t, f in (('押し 2・4・6 波', lambda e: h4n(e) in W[:3]), ('押し 全部', lambda e: h4n(e).startswith('押し')), ('推進 全部', lambda e: h4n(e).startswith('推進')), ('全部', lambda e: True)):
    L = [e for e in K if h4n(e) and f(e)]; X = [e for e in L if D(e) and M(e)]
    out.append(row(f'**{t}**', L)[:-1] + row('', X)[2:])
open('results/rep4allw_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
