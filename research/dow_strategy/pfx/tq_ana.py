import glob, pandas as pd, numpy as np
d = pd.concat([pd.read_pickle(p) for p in glob.glob('tq/*_p.pkl')]); d['t'] = pd.to_datetime(d.t)
mid = pd.Timestamp('2024-04-20')
def st(g):
    g = g.sort_values('t'); r = g.R.values; n = len(r)
    a, b = g[g.t < mid].R, g[g.t >= mid].R
    k = max(1, int(round(n * .05))); trim = np.sort(r)[:-k].mean() if n > k else np.nan
    c = np.cumsum(r); dd = (np.maximum.accumulate(c) - c).max()
    ok = n >= 15 and a.mean() > 0 and b.mean() > 0 and trim > 0
    return pd.Series(dict(n=n, avg=r.mean(), h1=a.mean(), h2=b.mean(), trim=trim, sum=r.sum(), dd=dd, ok='◎' if ok else ''))
s = d.groupby(['sym', 'v']).apply(st)
pd.set_option('display.width', 200)
print(s.round(2).to_string())
s = s.reset_index()
s['cell'] = s.apply(lambda r: f"{r.avg:+.2f}({int(r.n)}){r.ok}", axis=1)
print(s.pivot(index='sym', columns='v', values='cell').fillna('-')[list(dict.fromkeys(['T','T15','noER','ER15','noD','noH1','sideH','noTri','T2','Topen','Tband','R','Rslope','R6','R6slope','R8']))].to_string())
print(s[s.ok=='◎'].round(2).to_string())
print('pass', (s.ok=='◎').sum(), '/', len(s))
