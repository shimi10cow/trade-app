"""1/2 あなた「エントリー時点で 1 波の終わりを割っているものの成績（全部 H4 の 4 波の中）」: 土台（4,981 件）を labels.json の ew.H4.own で分ける。
b1＝入りの時点の H4 の 4 波の値段（4 波の安値、買いの場合。ヒゲ）が H4 の 1 波の終わりを越えて逆側にある（買い：4 波の安値 < 1 波の高値）。b1x＝どれだけ割ったか（H4 ATR、プラス＝割った）。
列：全体・H1 の 1〜3 波・H1 の 4 波以降。スプ込み 2R、1 回あたり R、前半〜2014 / 後半 2015〜。読むだけ。"""
import json, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4base.py')
B, r, yr, n, ev = G['B'], G['r'], G['yr'], G['n'], G['ev']
g = G
while 'P' not in g: g = g['G']
EW = {}
for s, w, c, ho in g['P']:
    for x in json.load(open(f'results/{w}/labels.json')): EW[(s, x['te'], x['v'])] = ((x.get('ew') or {}).get('H4') or {}).get('own') or {}
q = lambda e: EW.get((e['_s'], e['te'], e['v']), {})
BOX = [('全体', lambda e: True), ('H1 の 1〜3 波', lambda e: n(e) in (1, 2, 3)), ('H1 の 4 波以降', lambda e: n(e) is not None and n(e) >= 4)]
def cell(L):
    if len(L) < 30: return f"（{len(L)} 件・{round(r(L))}%）" if L else '—'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    f = lambda X: f"{round(r(X))}" if len(X) >= 30 else '—'
    return f"{round(r(L))}%・{ev(L):+.2f}R（{len(L)}）前{f(h)}・後{f(k)}"
out = ['# 土台：入りの時点で H4 の 1 波の終わりを割っているか（11 通貨、1/2）', '', f'土台 {len(B)} 件・{r(B):.1f}%・{ev(B):+.2f}R。', '',
       '| 分け | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
rows = [('1 波の終わりを割っていない', lambda e: q(e).get('b1') is False), ('1 波の終わりを割っている', lambda e: q(e).get('b1') is True), ('記録なし', lambda e: q(e).get('b1') is None)]
rows += [(f'割れ幅 {t}', (lambda a, b: lambda e: q(e).get('b1') is True and a <= q(e)['b1x'] < b)(a, b)) for a, b, t in ((0, 0.5, '0〜0.5 ATR'), (0.5, 1, '0.5〜1'), (1, 2, '1〜2'), (2, 99, '2 以上'))]
rows += [(f'割れまで残り {t}', (lambda a, b: lambda e: q(e).get('b1') is False and a <= -q(e)['b1x'] < b)(a, b)) for a, b, t in ((0, 0.5, '0〜0.5 ATR（すぐ上）'), (0.5, 1, '0.5〜1'), (1, 99, '1 以上'))]
for t, f in rows: out.append(f'| {t} | ' + ' | '.join(cell([e for e in B if bf(e) and f(e)]) for _, bf in BOX) + ' |')
open('results/rep4b1_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
