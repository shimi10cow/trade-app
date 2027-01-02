"""1/2 あなた「2R が一番いいのか。1R（直近だけ）でいいのか見たい」: htlcut の距離（H4・日足の逆の線まで、入りの向き、R）を何 R で切るかを変える。
押し全部・押し 4 波・全部で、切った後と切られた入り。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, collections, sys
sys.path.insert(0, 'wavecls')
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4allw.py')
import htlcut
K, h4n, r, yr, ev = G['K'], G['h4n'], G['r'], G['yr'], G['ev']
DS = {id(e): min([d for d in (htlcut.dist(e, 'D1'), htlcut.dist(e, 'H4')) if d is not None], default=None) for e in K if h4n(e)}
def c(L):
    if len(L) < 20: return f'（{len(L)} 件）'
    Y = collections.defaultdict(list)
    for e in L: Y[yr(e['te'])].append(e)
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    return f"{r(L):.1f}%・{ev(L):+.2f}R（{len(L)}）前{r(h) or 0:.0f}・後{r(k) or 0:.0f}・年 {sum(1 for y in Y if ev(Y[y]) > 0)}/{len(Y)}"
GR = (('押し 全部', lambda e: h4n(e).startswith('押し')), ('押し 4 波', lambda e: h4n(e) == '押し 4波'), ('全部', lambda e: True))
out = ['# 上位足の線の切り：何 R までで切るか（11 通貨、1/2）', '', '距離＝入りの値段から、入りの向きに一番近い逆の線（H4・日足）まで。−0.3R 以上を見る。', '']
for nm, f in GR:
    L = [e for e in K if h4n(e) and f(e)]
    out += [f'## {nm}（切りなし {c(L)}）', '', '| 切る距離 | 切った後（残り） | 切られた入り |', '|---|---|---|']
    for x in (0.5, 1, 1.5, 2, 3, 4, 6):
        cut = lambda e: DS[id(e)] is not None and DS[id(e)] < x
        out.append(f"| {x}R まで | {c([e for e in L if not cut(e)])} | {c([e for e in L if cut(e)])} |")
    out += ['', '| 線までの距離（その帯だけ） | 入り |', '|---|---|']
    for a, b in ((-0.3, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 3), (3, 4), (4, 6), (6, 999)):
        out.append(f"| {a}〜{b if b < 999 else ''}R | {c([e for e in L if DS[id(e)] is not None and a <= DS[id(e)] < b])} |")
    out.append(f"| 線なし | {c([e for e in L if DS[id(e)] is None])} |"); out.append('')
open('results/rep4htlr_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
