import pandas as pd, numpy as np, glob
A = pd.concat([pd.read_pickle(f) for f in glob.glob('gen/*.pkl')], ignore_index=True)
A['half'] = np.where(A.t < '2024-04-20', 1, 2); A['anyln'] = A[['fort', 'gate', 'h4sw', 'd1sw']].any(axis=1)
COND = {'そのまま': lambda d: d.R == d.R, 'H4ダウ同': lambda d: d.h4maj == 1, 'H4ダウ逆': lambda d: d.h4maj == 0, 'H4仮ダウ同': lambda d: d.h4prov == 1,
        'H4 1-4段': lambda d: d.leg.between(1, 4), 'H1ダウ同': lambda d: d.h1maj == 1, '日足75上': lambda d: d.d75side == 1,
        '日足75上向き': lambda d: d.d75slope == 1, '日足20>75': lambda d: d.d2075 == 1, 'H4傾き<.35': lambda d: d.sl4 < .35, 'H4傾き>=.35': lambda d: d.sl4 >= .35,
        'H4開き<2.5': lambda d: d.op < 2.5, 'H4伸び<3': lambda d: d.stretch < 3, 'H1 24本<2ATR': lambda d: d.run24 < 2, 'H1 24本>=2ATR': lambda d: d.run24 >= 2,
        '抵抗体で反発': lambda d: d.anyln, '抵抗体なし': lambda d: ~d.anyln, 'H4山谷': lambda d: d.h4sw, 'D帯>=2': lambda d: d.dband >= 2,
        'D点数>=2': lambda d: d.dscore >= 2, 'H4推進線': lambda d: d.imp4 == True, '日足推進線': lambda d: d.impd == True,
        '損切り狭い<1ATR': lambda d: d.risk_atr < 1, '損切り広い>=1ATR': lambda d: d.risk_atr >= 1}
def tm(x):
    k = max(1, int(len(x) * .05)); return x.sort_values().iloc[:-k].mean()
def ok(d): return len(d) >= 15 and d[d.half == 1].R.sum() > 0 and d[d.half == 2].R.sum() > 0 and d.R.mean() > 0 and tm(d.R) > 0
pairs = sorted(A.sym.unique())
print('== そのまま：1回あたりR（回数）、◎＝前後半＋・上位5%除いても＋ ==')
rows = []
for ea, g in A.groupby('ea'):
    r = {'EA': ea}
    for s in pairs:
        d = g[g.sym == s]; r[s] = f"{d.R.mean():+.2f}{'◎' if ok(d) else ''}({len(d)})" if len(d) else '-'
    rows.append(r)
pd.set_option('display.width', 300); pd.set_option('display.max_columns', 30)
print(pd.DataFrame(rows).set_index('EA').to_string()); print()
hits = []; n = 0
for ea, g in A.groupby('ea'):
    for s in pairs:
        for cn, f in COND.items():
            d = g[g.sym == s]; d = d[f(d)]; n += 1
            if ok(d):
                hits.append(dict(EA=ea, 通貨=s, 条件=cn, 回数=len(d), R=round(d.R.mean(), 2), 削=round(tm(d.R), 2), 前=round(d[d.half == 1].R.sum(), 1), 後=round(d[d.half == 2].R.sum(), 1), 年R=round(d.R.sum() / 5, 1)))
H = pd.DataFrame(hits); print('合格', len(H), '/', n)
print(H.sort_values(['通貨', 'EA']).to_string(index=False))
H.to_pickle('gen_hits.pkl')
