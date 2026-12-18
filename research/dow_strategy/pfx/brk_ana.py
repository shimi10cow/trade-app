import glob, sys, pandas as pd, numpy as np
d = pd.concat([pd.read_pickle(p) for p in glob.glob(sys.argv[1] + '/*.pkl')]); d['t'] = pd.to_datetime(d.t)
d = d[~(d.key.str.contains('US30') & (d.t < '2017-08-01'))]
def st(g):
    g = g.sort_values('t'); r = g.R.values; c = np.cumsum(r); k = max(1, round(len(r) * .05))
    per = '/'.join(f"{g[g.tag==t].R.mean():+.2f}" if (g.tag == t).any() else '  -  ' for t in ('anc', 'old', 'p'))
    ok = all(g[g.tag == t].R.mean() > 0 for t in ('anc', 'old', 'p') if (g.tag == t).any()) and np.sort(r)[:-k].mean() > 0
    return pd.Series(dict(n=len(r), avg=round(r.mean(), 3), per=per, trim=round(np.sort(r)[:-k].mean(), 2), sum=round(r.sum(), 1),
                          dd=round((np.maximum.accumulate(c) - c).max(), 1), ok='◎' if ok else ''))
pd.set_option('display.width', 200)
print(d.groupby(['key', 'h'], sort=False).apply(st).to_string())
