"""Re-classify the areas with the research auto TLs added (the user's lines are incomplete): for each area, did an established auto TL
(3rd point or later, H4 / D1) get touched between 24h before the area and its end?  And did rule ① / ② fire in it?"""
import sys, pickle, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import tl3_check as K
from tl3_check import M3, TR, V, trig, av, sym
tj = TR.tj
A = TR.A
r1 = {s: M3[s]['h4tl'] | M3[s]['d1tl'] for s in (1, -1)}
D1_ = TR.evaluate(lambda s: r1[s] & trig(s) & av(s)); D2_ = TR.evaluate(lambda s: trig(s) & (s * (V.h4.ma20.values - V.h4.ma75.values) > 0) & av(s))
for D in (D1_, D2_): D['tj'] = tj[D.i]
rows = []
for a in A:
    w = (tj >= a['a'] - 1440) & (tj <= a['b']); s = a['s']
    h4t, d1t = M3[s]['h4tl'][w].any(), M3[s]['d1tl'][w].any()
    f = lambda D: bool(((D.s == s) & (D.tj >= a['a'] - 2880) & (D.tj <= a['b'])).any())
    typ = a['typ']; extra = ('H4' if h4t else '') + ('・日足' if d1t else '')
    rows.append(dict(型_あなたの線=typ, 自動TLタッチ=extra.strip('・') or 'なし', 案1が入った=f(D1_), 案2が入った=f(D2_)))
R = pd.DataFrame(rows); pd.set_option('display.width', 200)
print(f'{sym}: エリア {len(R)}')
print(pd.crosstab(R.型_あなたの線, R.自動TLタッチ, margins=True).to_string())
print('\n型ごと: 案①（TL3点目以降＋H1ブレイク＋TL割れ回避）/ 案②（素の形＋TL割れ回避）が入ったエリアの数')
print(R.groupby('型_あなたの線').agg(エリア=('案1が入った', 'size'), 案1=('案1が入った', 'sum'), 案2=('案2が入った', 'sum')).to_string())
print('自動TLタッチの有無別:'); print(R.assign(TL=R.自動TLタッチ != 'なし').groupby('TL').agg(エリア=('案1が入った', 'size'), 案1=('案1が入った', 'sum'), 案2=('案2が入った', 'sum')).to_string())
