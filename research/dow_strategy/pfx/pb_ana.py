import pandas as pd, numpy as np, glob
d = pd.concat([pd.read_pickle(f) for f in glob.glob('pb/*.pkl')]).sort_values('t')
def dd(x):
    c = np.cumsum(x); return float((np.maximum.accumulate(np.r_[0, c])[1:] - c).max()) if len(c) else 0
P = ['anc', 'old', 'p']
rows = []
for k, g in d.groupby('key'):
    def st(col, v):
        x = g[col].fillna(0).values; per = [g[g.tag == t][col].fillna(0).sum() / max(1, (g.tag == t).sum()) for t in P]
        f = g[col].notna().mean(); af = g[col].dropna().mean()
        rows.append(dict(key=k, v=v, fill=round(f * 100), per_fill=round(af, 2), per_sig=round(x.mean(), 3), tot=round(x.sum(), 1),
                         dd=round(dd(x), 1), anc=round(per[0], 2), old=round(per[1], 2), p=round(per[2], 2), worst_per=round(min(per), 2)))
    st('base', 'base')
    for c in [c for c in g.columns if c.startswith(('lim', 'cut'))]: st(c, c)
r = pd.DataFrame(rows); r.to_csv('pb_summary.csv', index=False)
b = r[r.v == 'base'].set_index('key')
r['d_sig'] = r.apply(lambda x: x.per_sig - b.loc[x.key, 'per_sig'], axis=1)
r['d_tot'] = r.apply(lambda x: x.tot - b.loc[x.key, 'tot'], axis=1)
r['d_dd'] = r.apply(lambda x: x.dd - b.loc[x.key, 'dd'], axis=1)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 500)
print(b[['fill', 'per_sig', 'tot', 'dd', 'anc', 'old', 'p']])
print('\n== variant averages across EAs (diff vs base) ==')
agg = r[r.v != 'base'].groupby('v').agg(fill=('fill', 'mean'), d_sig=('d_sig', 'mean'), d_tot=('d_tot', 'mean'), d_dd=('d_dd', 'mean'),
        better_tot=('d_tot', lambda s: (s > 0).sum()), better_dd=('d_dd', lambda s: (s < 0).sum()), n=('d_tot', 'size'))
print(agg.round(2))
print('\n== best variant per EA by total (needs every period > 0) ==')
for k, g in r[r.v != 'base'].groupby('key'):
    g2 = g[g.worst_per > 0].sort_values('d_tot', ascending=False).head(3)
    print(k, 'base tot', b.loc[k, 'tot'], 'dd', b.loc[k, 'dd']); print(g2[['v', 'fill', 'per_fill', 'tot', 'dd', 'anc', 'old', 'p']].to_string(index=False))
