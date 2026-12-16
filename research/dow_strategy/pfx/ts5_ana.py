import glob, pandas as pd, numpy as np
f = pd.concat([pd.read_pickle(p) for p in glob.glob('ts5/*.pkl')], ignore_index=True)
f['t'] = pd.to_datetime(f.t); f['half'] = np.where(f.t < '2024-04-20', 1, 2)
f['ext'] = f.run24 >= 2; f['fam'] = f.key.str.split('@').str[0]
rules = [c for c in f.columns if c.startswith('R_')]
def t5(v):
    v = np.sort(np.asarray(v)); k = max(1, int(len(v) * .05)); return v[:-k].mean() if len(v) > k else np.nan
print('EA', f.key.nunique(), '取引', len(f), '伸びた後', int(f.ext.sum()))
rows = []
for k, g in f.groupby('key'):
    m = g.ext.to_numpy()
    for c in rules:
        R2 = np.where(m, g[c], g.R); ch = int((m & (g[c] != g.R)).sum())
        h = [R2[(g.half == i).to_numpy()].mean() - g.R[g.half == i].mean() for i in (1, 2)]
        rows.append(dict(key=k, fam=k.split('@')[0], rule=c, n=len(g), n_ext=int(m.sum()), changed=ch, base=g.R.mean(),
                         d=R2.mean() - g.R.mean(), t5d=t5(R2) - t5(g.R), h1=h[0], h2=h[1]))
o = pd.DataFrame(rows); o['ok'] = (o.h1 > 0) & (o.h2 > 0) & (o.t5d > 0)
pd.set_option('display.width', 230); pd.set_option('display.max_rows', 300)
print('\n[EA ごと] 一番良い組（伸びた後の入りだけに付けた時の平均Rの差）')
b = o.sort_values('d', ascending=False).groupby('key').head(1).sort_values('d', ascending=False)
print(b.to_string(index=False, float_format='%+.3f'))
print('\n前後半とも＋・上位5%除いても＋ の組:', int(o.ok.sum()), '/', len(o), '（伸びた後10回以上:', int((o.ok & (o.n_ext >= 10)).sum()), '）')
print('\n[ルールごと] 全EAまとめ（取引数で重み）と、良くなるEAの数')
agg = []
for c in rules:
    R2 = np.where(f.ext, f[c], f.R); oo = o[o.rule == c]
    agg.append(dict(rule=c, d=R2.mean() - f.R.mean(), h1=R2[(f.half == 1).to_numpy()].mean() - f.R[f.half == 1].mean(),
                    h2=R2[(f.half == 2).to_numpy()].mean() - f.R[f.half == 2].mean(), better=int((oo.d > 0.005).sum()), worse=int((oo.d < -0.005).sum())))
print(pd.DataFrame(agg).sort_values('d', ascending=False).to_string(index=False, float_format='%+.3f'))
print('\n[EA の種類ごと] 一番良い組')
fr = []
for fam, g in f.groupby('fam'):
    for c in rules:
        R2 = np.where(g.ext, g[c], g.R); fr.append(dict(fam=fam, rule=c, n=len(g), n_ext=int(g.ext.sum()), d=R2.mean() - g.R.mean(),
            h1=R2[(g.half == 1).to_numpy()].mean() - g.R[g.half == 1].mean(), h2=R2[(g.half == 2).to_numpy()].mean() - g.R[g.half == 2].mean()))
print(pd.DataFrame(fr).sort_values('d', ascending=False).groupby('fam').head(1).sort_values('d', ascending=False).to_string(index=False, float_format='%+.3f'))
