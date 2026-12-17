import glob, pandas as pd, numpy as np
def t5(v):
    v = np.sort(np.asarray(v)); k = max(1, int(len(v) * .05)); return v[:-k].mean() if len(v) > k else np.nan
pd.set_option('display.width', 240)
f = pd.concat([pd.read_pickle(p) for p in glob.glob('ts7/*.pkl')], ignore_index=True)
cols = [c for c in f.columns if c.startswith('R_')]; HS = [c[2:] for c in cols]
print('EA', f.key.nunique(), '取引', len(f))
rows = []
for k, g in f.groupby('key'):
    r = dict(key=k, n=len(g), per=','.join(sorted(g.tag.unique())), base=g.R.mean())
    for c, h in zip(cols, HS):
        r[h + 'h'] = g[c].mean() - g.R.mean()
        r['ch' + h] = int((g[c] != g.R).sum())
        per = [g[c][g.tag == t].mean() - g.R[g.tag == t].mean() for t in sorted(g.tag.unique())]
        r['ok' + h] = all(d > 0 for d in per) and t5(g[c]) > t5(g.R) and g.tag.nunique() >= 2
    rows.append(r)
o = pd.DataFrame(rows)
print(o[['key', 'n', 'per', 'base'] + [h + 'h' for h in HS] + ['ch' + h for h in HS]].to_string(index=False, float_format='%+.3f'))
print('\n全期間でプラス（2期間以上）かつ上位5%除いても＋:')
for h in HS: print(h + 'h', list(o.key[o['ok' + h]]))
print('\n全EAまとめ（20年）:', ' | '.join(f"{h}h {f[c].mean() - f.R.mean():+.3f}（変わる {int((f[c] != f.R).sum())} 回）" for c, h in zip(cols, HS)))
for t in ('anc', 'old', 'p'):
    g = f[f.tag == t]; print(t, ' | '.join(f"{h}h {g[c].mean() - g.R.mean():+.3f}" for c, h in zip(cols, HS)))
f['fam'] = f.key.str.split('@').str[0]
print('\nEA の種類ごと（20年）')
print(pd.DataFrame([dict(fam=fm, n=len(g), **{h + 'h': g[c].mean() - g.R.mean() for c, h in zip(cols, HS)}) for fm, g in f.groupby('fam')]).to_string(index=False, float_format='%+.3f'))
