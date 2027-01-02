"""1/2 あなた「H1 の波の入りごとに、その時の逆向きの数え（H1）で傾向を見る。例えば H1 の 3 波で逆向きが推進何波なら押しすぎ、という指標になるのでは」:
土台（4,981 件）を H1 の入りの向きの数え（own）× H1 の逆向きの数え（opp）で分ける。スプ込み 2R、1 回あたり R、前半〜2014 / 後半 2015〜。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4base.py')
B, r, yr, n, ev = G['B'], G['r'], G['yr'], G['n'], G['ev']
def op(e):
    o = (e['lab']['H1'].get('opp') or {})
    if not o.get('n'): return '逆向きの数えなし'
    k = o['n']; return f"{o['ph']} {k}波" if k <= 5 else f"{o['ph']} 6波以上"
def cell(L):
    if len(L) < 30: return f"（{len(L)} 件・{round(r(L))}%）" if L else '—'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    f = lambda X: f"{round(r(X))}" if len(X) >= 30 else '—'
    return f"{round(r(L))}%・{ev(L):+.2f}R（{len(L)}）前{f(h)}・後{f(k)}"
ROWS = ['逆向きの数えなし'] + [f"{'推進' if k % 2 else '押し'} {k}波" for k in range(1, 6)] + ['推進 6波以上', '押し 6波以上']
W = [1, 2, 3, 4, 6]
out = ['# 土台：H1 の入りの向きの数え × H1 の逆向きの数え（11 通貨、1/2）', '', f'土台 {len(B)} 件・{r(B):.1f}%・{ev(B):+.2f}R。行＝H1 の逆向きの数え（買いなら下降の数え）、列＝H1 の入りの向きの数え。30 件未満は（件数・2R）。', '',
       '| 逆向き ＼ 入りの向き | ' + ' | '.join(f'{w} 波' for w in W) + ' |', '|---' * (len(W) + 1) + '|']
for t in ROWS:
    out.append(f'| {t} | ' + ' | '.join(cell([e for e in B if n(e) == w and op(e) == t]) for w in W) + ' |')
out.append(f"| 全部 | " + ' | '.join(cell([e for e in B if n(e) == w]) for w in W) + ' |')
open('results/rep4opp_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
