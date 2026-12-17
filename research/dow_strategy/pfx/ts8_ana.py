import glob, pandas as pd, numpy as np
def t5(v):
    v = np.sort(np.asarray(v)); k = max(1, int(len(v) * .05)); return v[:-k].mean() if len(v) > k else np.nan
pd.set_option('display.width', 240); pd.set_option('display.max_rows', 300)
f = pd.concat([pd.read_pickle(p) for p in glob.glob('ts8/*.pkl')], ignore_index=True)
f['fam'] = f.key.str.split('@').str[0]
V = {'R_h4_0_0': '入ってすぐ', 'R_h4_0_24': '1日後', 'R_h4_0_48': '2日後', 'R_h4_0_96': '4日後', 'R_h4_0_144': '6日後', 'R_h4_0_240': '10日後', 'R_h4_1_0': '+1R から'}
print('EA', f.key.nunique(), '取引', len(f))
rows = []
for k, g in f.groupby('key'):
    r = dict(key=k, n=len(g), per=''.join(t[0] for t in sorted(g.tag.unique())), base=g.R.mean())
    for c, nm in V.items():
        per = {t: g[c][g.tag == t].mean() - g.R[g.tag == t].mean() for t in g.tag.unique()}
        r[nm] = g[c].mean() - g.R.mean(); r[nm + '変'] = int((g[c] != g.R).sum())
        r[nm + 'ok'] = len(per) >= 2 and all(v > 0 for v in per.values()) and t5(g[c]) > t5(g.R) and r[nm + '変'] >= 5
        r[nm + 'ng'] = len(per) >= 2 and all(v < 0 for v in per.values()) and r[nm + '変'] >= 5
    rows.append(r)
o = pd.DataFrame(rows).sort_values('入ってすぐ', ascending=False)
print(o[['key', 'n', 'per', 'base'] + list(V.values()) + ['入ってすぐ変', '4日後変', '+1R から変']].to_string(index=False, float_format='%+.3f'))
for nm in V.values():
    print(f'\n{nm}: 全期間＋・上位5%除いても＋（変わる5回以上）', list(o.key[o[nm + 'ok']]))
    print(f'{nm}: 全期間－', list(o.key[o[nm + 'ng']]))
print('\n全体（20年）:', ' | '.join(f"{nm} {f[c].mean() - f.R.mean():+.3f}（変わる {int((f[c] != f.R).sum())} 回）" for c, nm in V.items()))
for t in ('anc', 'old', 'p'):
    g = f[f.tag == t]; print(t, ' | '.join(f"{nm} {g[c].mean() - g.R.mean():+.3f}" for c, nm in V.items()))
print('\nEA の種類ごと')
fr = []
for fm, g in f.groupby('fam'):
    d = dict(fam=fm, n=len(g))
    for c, nm in V.items():
        d[nm] = g[c].mean() - g.R.mean(); d[nm + '変'] = int((g[c] != g.R).sum())
        for t in ('anc', 'old', 'p'):
            gg = g[g.tag == t]; d[nm + '_' + t] = (gg[c].mean() - gg.R.mean()) if len(gg) else np.nan
    fr.append(d)
print(pd.DataFrame(fr).sort_values('入ってすぐ', ascending=False).to_string(index=False, float_format='%+.3f'))
