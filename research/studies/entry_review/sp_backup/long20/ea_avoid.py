"""Existing EAs (live D-series + EURUSD rules) with the TL-break avoidance applied afterwards: which trades would be skipped, and their R."""
import sys, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import tl_avoid as V
from rvlib import trades
sym = V.sym; H1 = V.H1
T = trades(sym); T['s'] = np.where(T.side.astype(str).str.lower().str[0].isin(['b', '1']), 1, -1)
i = np.searchsorted(H1.index.values + np.timedelta64(1, 'h'), pd.DatetimeIndex(T.t).values, side='right') - 1
T['avoid'] = [bool(V.AV[s]['H4'][k] | V.AV[s]['D1'][k]) if k >= 0 else False for s, k in zip(T.s, i)]
T['period'] = np.where(pd.DatetimeIndex(T.t) < '2024-07-01', '前半', '後半')
g = T.groupby(['src', 'key']).apply(lambda X: pd.Series(dict(回数=len(X), 合計R=np.round(X.R.sum(), 1), 回避で消える回数=int(X.avoid.sum()), 消えるRの合計=np.round(X.R[X.avoid].sum(), 1),
        消える平均R=np.round(X.R[X.avoid].mean(), 2), 残る平均R=np.round(X.R[~X.avoid].mean(), 2), 前半の消えるR=np.round(X.R[X.avoid & (X.period == '前半')].sum(), 1), 後半の消えるR=np.round(X.R[X.avoid & (X.period == '後半')].sum(), 1))))
pd.set_option('display.width', 250); print(f'{sym} 2021-12〜'); print(g.to_string())
a = T.groupby('src').apply(lambda X: f"消える {int(X.avoid.sum())}回 {X.R[X.avoid].sum():+.1f}R（平均{X.R[X.avoid].mean():+.2f}） / 残る平均 {X.R[~X.avoid].mean():+.2f}")
print(a.to_string())
