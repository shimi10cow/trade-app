import glob, pandas as pd, numpy as np
d = pd.concat([pd.read_pickle(p) for p in glob.glob('qx/*.pkl')]); d['t'] = pd.to_datetime(d.t)
d['per'] = np.where(d.t < '2016-10-20', 'anc', np.where(d.t < '2021-10-20', 'old', 'p'))
def st(g):
    g = g.sort_values('t'); r = g.R.values; c = np.cumsum(r); k = max(1, round(len(r) * .05))
    pm = {p: g[g.per == p].R.mean() for p in ('anc', 'old', 'p') if (g.per == p).sum() >= 8}
    trim = np.sort(r)[:-k].mean(); dd = (np.maximum.accumulate(c) - c).max()
    ok = len(r) >= 30 and len(pm) >= 2 and all(v > 0 for v in pm.values()) and trim > 0
    return pd.Series(dict(from_=str(g.start.iloc[0].date()), n=len(r), avg=round(r.mean(), 2),
                          per=' / '.join(f'{p}{pm[p]:+.2f}' for p in pm), trim=round(trim, 2), sum=round(r.sum(), 1), dd=round(dd, 1), ok='◎' if ok else ''))
s = d.groupby(['v', 'sym']).apply(st)
pd.set_option('display.width', 200); pd.set_option('display.max_rows', 200)
print(s.sort_values(['v', 'avg'], ascending=[True, False]).to_string())
s.to_pickle('qx_stats.pkl')
