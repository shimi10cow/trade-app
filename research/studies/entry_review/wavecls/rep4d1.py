"""1/2 あなた「一回日足の波で分けてみて、その上でチャートを見る」: 土台（H4 押し 4 波の EA、4,981 件）を日足の入りの向きの数え（lab.D1.own）で分ける。
列：全体・H1 の 1〜3 波・H1 の 4 波以降。日足の逆向きの数え（lab.D1.opp）も。スプ込み 2R、1 回あたり R、前半〜2014 / 後半 2015〜。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4base.py')
B, r, yr, n, ev = G['B'], G['r'], G['yr'], G['n'], G['ev']
def d1(e, side='own'):
    o = (e['lab'].get('D1') or {}).get(side) or {}
    if not o.get('n'): return '数えなし'
    k = o['n']; return f"{o['ph']} {k}波" if k <= 6 else f"{o['ph']} 7波以上"
BOX = [('全体', lambda e: True), ('H1 の 1〜3 波', lambda e: n(e) in (1, 2, 3)), ('H1 の 4 波以降', lambda e: n(e) is not None and n(e) >= 4)]
def cell(L):
    if len(L) < 30: return f"（{len(L)} 件・{round(r(L))}%）" if L else '—'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    f = lambda X: f"{round(r(X))}" if len(X) >= 30 else '—'
    return f"{round(r(L))}%・{ev(L):+.2f}R（{len(L)}）前{f(h)}・後{f(k)}"
ROWS = ['数えなし'] + [f"{'推進' if k % 2 else '押し'} {k}波" for k in range(1, 7)] + ['推進 7波以上', '押し 7波以上']
out = ['# 土台：日足の何波目か（11 通貨、1/2）', '', f'土台 {len(B)} 件・{r(B):.1f}%・{ev(B):+.2f}R。30 件未満は（件数・2R）。', '']
for side, t in (('own', '日足の入りの向きの数え'), ('opp', '日足の逆向きの数え')):
    out += [f'## {t}', '', '| 日足 | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
    for k in ROWS:
        L0 = [e for e in B if d1(e, side) == k]
        if L0: out.append(f'| {k} | ' + ' | '.join(cell([e for e in L0 if bf(e)]) for _, bf in BOX) + ' |')
    out.append('')
open('results/rep4d1_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
