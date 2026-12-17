import glob, pandas as pd, numpy as np
mid = pd.Timestamp('2024-04-20')
def st(g):
    g = g.sort_values('t'); r = g.R.values; n = len(r); c = np.cumsum(r)
    k = max(1, round(n * .05)); trim = np.sort(r)[:-k].mean() if n > k else np.nan
    a, b = g[g.t < mid].R.mean(), g[g.t >= mid].R.mean()
    top3 = np.sort(r)[-3:].sum()
    return pd.Series(dict(n=n, 勝率=(r > 0).mean()*100, 平均=r.mean(), 前半=a, 後半=b, 上位5除=trim, 合計=r.sum(), 上位3回=top3, 上位3除合計=r.sum()-top3,
                          DD=(np.maximum.accumulate(c) - c).max(), ok='◎' if n >= 15 and a > 0 and b > 0 and trim > 0 else ''))
pd.set_option('display.width', 220)
R = pd.read_pickle('rq/R_EURUSD_p.pkl'); R['R'] = R.Reng; R['t'] = pd.to_datetime(R.t)
print('R@EURUSD'); print(R.groupby('v', sort=False).apply(st).round(2).to_string())
A = pd.read_pickle('rq/A_EURUSD_p.pkl'); A['t'] = pd.to_datetime(A.t)
print('A@EURUSD'); print(A.groupby('v', sort=False).apply(st).round(2).to_string())
O = pd.concat([pd.read_pickle(p) for p in glob.glob('rq/A_*_p.pkl') if 'EURUSD' not in p]); O['t'] = pd.to_datetime(O.t)
print('A other symbols'); print(O.groupby(['sym', 'v']).apply(st).round(2).to_string())
