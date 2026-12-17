import glob, pandas as pd, numpy as np
fr = []
for p in glob.glob('tq/*_*.pkl'):
    tag = p.split('_')[-1][:-4]; d = pd.read_pickle(p); d['tag'] = tag; fr.append(d)
d = pd.concat(fr); d['t'] = pd.to_datetime(d.t)
V = ['T','Tband','noER','R','Rslope','R6','R6slope','R8']
d = d[d.v.isin(V) & d.sym.isin(['EURJPY','GBPUSD','USDJPY','USDCHF','EURUSD'])]
def st(g):
    r = g.sort_values('t').R.values; c = np.cumsum(r); k = max(1, round(len(r)*.05))
    per = ' '.join(f"{g[g.tag==t].R.mean():+.2f}" if (g.tag==t).any() else '  -  ' for t in ('anc','old','p'))
    ok = all(g[g.tag==t].R.mean() > 0 for t in ('anc','old','p')) and np.sort(r)[:-k].mean() > 0
    return pd.Series(dict(n=len(r), avg=round(r.mean(),3), per=per, trim=round(np.sort(r)[:-k].mean(),2), dd=round((np.maximum.accumulate(c)-c).max(),1), ok='◎' if ok else ''))
pd.set_option('display.width', 200)
print(d.groupby(['sym','v']).apply(st).to_string())
