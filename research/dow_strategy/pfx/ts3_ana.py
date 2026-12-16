import glob, pandas as pd, numpy as np
f = pd.concat([pd.read_pickle(p) for p in glob.glob('ts3/*.pkl')], ignore_index=True)
f = f[~f.key.str.startswith('DC')]
def t5(v):
    v = np.sort(np.asarray(v)); k = max(1, int(len(v) * .05)); return v[:-k].mean() if len(v) > k else np.nan
rules = [c for c in f.columns if c.startswith('R_')]
f['ext'] = f.run24 >= 2
print('件数', len(f), '伸びた後(run24>=2)の割合 %.0f%%' % (100 * f.ext.mean()))
print(f.groupby('key').agg(n=('R', 'size'), R=('R', 'mean'), ext=('ext', 'mean'), run24=('run24', 'median')).round(2).to_string())
# 1) per key: best rule applied to extended entries only; per period deltas
out = []
for k, g in f.groupby('key'):
    m = g.ext.to_numpy(); base = g.R.mean()
    for c in rules:
        R2 = np.where(m, g[c], g.R)
        per = {t: (R2[(g.tag == t).to_numpy()].mean() - g.R[g.tag == t].mean()) for t in ('anc', 'old', 'p')}
        out.append(dict(key=k, rule=c, n_ext=int(m.sum()), d=R2.mean() - base, t5d=t5(R2) - t5(g.R), **per))
o = pd.DataFrame(out)
o['all3'] = (o[['anc', 'old', 'p']] > 0).all(axis=1)
pd.set_option('display.width', 220)
print('\n各EAで一番良いルール（伸びた後の入りだけに付けた時）')
print(o.sort_values('d', ascending=False).groupby('key').head(1).to_string(index=False, float_format='%+.3f'))
print('\n3期間とも＋ かつ 上位5%除く差も＋ の組:', int((o.all3 & (o.t5d > 0)).sum()), '/', len(o))
print(o[o.all3 & (o.t5d > 0)].sort_values('d', ascending=False).head(20).to_string(index=False, float_format='%+.3f'))
# 2) pooled: rule over all EAs (extended only), and over all entries
print('\n全EAまとめ（平均Rの差）')
pool = []
for c in rules:
    R2e = np.where(f.ext, f[c], f.R); R2a = f[c]
    pool.append(dict(rule=c, ext_only=R2e.mean() - f.R.mean(), all=R2a.mean() - f.R.mean(),
                     ext_anc=R2e[(f.tag == 'anc').to_numpy()].mean() - f.R[f.tag == 'anc'].mean(),
                     ext_old=R2e[(f.tag == 'old').to_numpy()].mean() - f.R[f.tag == 'old'].mean(),
                     ext_p=R2e[(f.tag == 'p').to_numpy()].mean() - f.R[f.tag == 'p'].mean()))
print(pd.DataFrame(pool).sort_values('ext_only', ascending=False).to_string(index=False, float_format='%+.3f'))
# 3) stagnated extended entries: their later result
print('\n伸びた後の入りで、N本後に+X R未満（停滞）の取引のその後の平均R（件数）')
