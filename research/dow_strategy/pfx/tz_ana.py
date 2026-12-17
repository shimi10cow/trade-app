import glob, pandas as pd, numpy as np
def t5(v):
    v = np.sort(np.asarray(v)); k = max(1, int(len(v) * .05)); return v[:-k].mean() if len(v) > k else np.nan
pd.set_option('display.width', 220)
print('[1] エンジン系（T2・T・R）：損切りを追い始める時間ごと（平均R / 上位5%除く / 回数）')
z = pd.concat([pd.read_pickle(p) for p in glob.glob('tz/*.pkl')])
for (k, tag), g in z.groupby(['key', 'tag']):
    row = []
    for h, gg in g.groupby('h', sort=False):
        row.append(f"{h:>4}: {gg.R.mean():+.2f}/{t5(gg.R):+.2f}/{len(gg)}")
    print(f'{k} {tag}: ' + ' | '.join(row))
T2 = z[z.key == 'T2@EURUSD']
if T2.tag.nunique() == 3:
    print('T2 20年合計:', ' | '.join(f"{h}: {g.R.mean():+.3f}/{t5(g.R):+.3f}/{len(g)}" for h, g in T2.groupby('h', sort=False)))
print('\n[2] ほかのEA：入って○時間たっても追い始めていなければ、自分の追い方で追い始める（直近5年、平均Rの差）')
f = pd.concat([pd.read_pickle(p) for p in glob.glob('ts6/*.pkl')], ignore_index=True)
f['t'] = pd.to_datetime(f.t); f['half'] = np.where(f.t < '2024-04-20', 1, 2)
cols = [c for c in f.columns if c.startswith('R_')]
rows = []
for k, g in f.groupby('key'):
    r = dict(key=k, n=len(g), base=g.R.mean())
    for c in cols:
        r[c.replace('R_', '') + 'h'] = g[c].mean() - g.R.mean(); r['ch' + c[2:]] = int((g[c] != g.R).sum())
        r['ok' + c[2:]] = all((g[c][g.half == i].mean() - g.R[g.half == i].mean()) > 0 for i in (1, 2)) and t5(g[c]) > t5(g.R)
    rows.append(r)
o = pd.DataFrame(rows)
show = ['key', 'n', 'base'] + [c.replace('R_', '') + 'h' for c in cols] + ['ch' + c[2:] for c in cols]
print(o[show].to_string(index=False, float_format='%+.3f'))
print('\n前後半とも＋・上位5%除いても＋:'); 
for c in cols: print(c, list(o.key[o['ok' + c[2:]]]))
print('\n全EAまとめ:', ' | '.join(f"{c[2:]}h {f[c].mean() - f.R.mean():+.3f}（変わる {int((f[c] != f.R).sum())} 回）" for c in cols))
