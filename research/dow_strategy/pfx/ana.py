import pandas as pd, numpy as np, glob
A = pd.concat([pd.read_pickle(f) for f in glob.glob('p_*.pkl')], ignore_index=True)
A['half'] = np.where(A.t < '2024-04-20', 1, 2)
FX = A[~A.sym.isin(['EURUSD', 'USDJPY'])]
conds = {
 'そのまま': lambda d: d.R == d.R,
 'H4ダウ同': lambda d: d.h4maj == 1,
 'H4仮ダウ同': lambda d: d.h4prov == 1,
 'H4 1-4段': lambda d: d.leg.between(1, 4),
 'H1ダウ同': lambda d: d.h1maj == 1,
 '日足75の上': lambda d: d.d75side == 1,
 '日足75上向き': lambda d: d.d75slope == 1,
 '日足20>75': lambda d: d.d2075 == 1,
 '条件7(傾き<.35)': lambda d: d.sl4 < 0.35,
 'H4伸び<3ATR': lambda d: d.stretch < 3,
 'H4ダウ+日足75上向き': lambda d: (d.h4maj == 1) & (d.d75slope == 1),
 'H4ダウ+日足20>75': lambda d: (d.h4maj == 1) & (d.d2075 == 1),
 'H4ダウ+条件7': lambda d: (d.h4maj == 1) & (d.sl4 < 0.35),
}
def st(d):
    if not len(d): return '-'
    k = max(1, int(len(d) * .05)); trim = d.R.sort_values().iloc[:-k].mean()
    h1 = d[d.half == 1].R.sum(); h2 = d[d.half == 2].R.sum()
    return f'{len(d)}回 {d.R.mean():+.2f} 前{h1:+.0f}/後{h2:+.0f} 削{trim:+.2f}'
print('== 9通貨まとめ ==')
for k, f in conds.items():
    d = FX[f(FX)]; o = FX[~f(FX)]
    print(f'{k:16s} 残す {st(d):40s} 外す {st(o)}')
print()
rows = []
for k, f in conds.items():
    r = {'条件': k}
    for s in sorted(A.sym.unique()):
        d = A[(A.sym == s)]; d = d[f(d)]
        ok = len(d) >= 15 and d[d.half == 1].R.sum() > 0 and d[d.half == 2].R.sum() > 0
        k5 = max(1, int(len(d) * .05)); tr = d.R.sort_values().iloc[:-k5].mean() if len(d) else np.nan
        r[s] = f"{d.R.mean():+.2f}{'◎' if ok and tr > 0 else ('○' if ok else '')}({len(d)})" if len(d) else '-'
    rows.append(r)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 20)
print(pd.DataFrame(rows).set_index('条件').to_string())
