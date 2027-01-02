"""1/2 あなた「日足と H4 のダウを見る」: 土台（H4 押し 4 波の EA、重なりは 1 件）を日足・H4 のダウの向き（d1・h4：入りの向きと同じ＝1、逆＝−1、はっきりしない＝0）で分ける。
3 列：全体・H1 の押し（2・4 波）・H1 の推進（1・3 波）。スプ込み 2R、1 回あたり R、前半〜2014 / 後半 2015〜。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4base.py')
B, r, yr, n, ev = G['B'], G['r'], G['yr'], G['n'], G['ev']
BOX = [('全体', lambda e: True), ('H1 の押し（2・4 波）', lambda e: n(e) in (2, 4)), ('H1 の推進（1・3 波）', lambda e: n(e) in (1, 3))]
def cell(L):
    if len(L) < 30: return f"（{len(L)} 件）" if L else '—'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    q = lambda X: f"{round(r(X))}" if len(X) >= 30 else '—'
    return f"{round(r(L))}%・{ev(L):+.2f}R（{len(L)}）前{q(h)}・後{q(k)}"
nm = {1: '同じ', -1: '逆', 0: 'はっきりしない'}
out = ['# 土台：日足・H4 のダウの向き（11 通貨、重なりは 1 件、1/2）', '', f'土台 {len(B)} 件・{r(B):.1f}%・{ev(B):+.2f}R。', '']
def tab(title, g, keys):
    out.extend([f'## {title}', '', '| 分け | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * (len(BOX) + 1) + '|'])
    for k in keys:
        out.append(f'| {k} | ' + ' | '.join(cell([e for e in B if bf(e) and g(e) == k]) for _, bf in BOX) + ' |')
    out.append('')
tab('日足のダウ', lambda e: nm.get(e['d1']), ['同じ', 'はっきりしない', '逆'])
tab('H4 のダウ', lambda e: nm.get(e['h4']), ['同じ', 'はっきりしない', '逆'])
tab('日足 × H4', lambda e: f"日足 {nm.get(e['d1'])}・H4 {nm.get(e['h4'])}", [f'日足 {a}・H4 {b}' for a in ('同じ', 'はっきりしない', '逆') for b in ('同じ', 'はっきりしない', '逆')])
print(collections.Counter((e['d1'], e['h4']) for e in B))
open('results/rep4dow_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
