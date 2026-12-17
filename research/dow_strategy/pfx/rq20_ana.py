import glob, pandas as pd, numpy as np
fr = []
for p in glob.glob('rq20/*.pkl'):
    d = pd.read_pickle(p); d['tag'] = p.split('_')[-1][:-4]; d['ea'] = p.split('/')[-1][0]; fr.append(d)
d = pd.concat(fr); d['t'] = pd.to_datetime(d.t)
if 'Reng' in d: d.loc[d.ea == 'R', 'R'] = d.loc[d.ea == 'R', 'Reng']
def st(g):
    g = g.sort_values('t'); r = g.R.values; n = len(r); c = np.cumsum(r); k = max(1, round(n * .05))
    per = {t: g[g.tag == t].R.mean() for t in ('anc', 'old', 'p')}
    top = np.sort(r)[-5:].sum()
    ok = all(v > 0 for v in per.values() if v == v) and np.sort(r)[:-k].mean() > 0
    return pd.Series(dict(n=n, 勝率=round((r > 0).mean()*100), 平均=r.mean(), 期間='/'.join(f'{per[t]:+.2f}' if per[t] == per[t] else '-' for t in ('anc', 'old', 'p')),
                          上位5除=np.sort(r)[:-k].mean(), 合計=r.sum(), 上位5回除合計=r.sum() - top, DD=(np.maximum.accumulate(c) - c).max(),
                          合計DD=r.sum() / (np.maximum.accumulate(c) - c).max(), ok='◎' if ok else ''))
pd.set_option('display.width', 220)
print(d.groupby(['ea', 'sym', 'v'], sort=False).apply(st).round(2).to_string())
