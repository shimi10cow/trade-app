import pandas as pd, numpy as np, glob, sys
A = pd.concat([pd.read_pickle(f) for f in glob.glob('gen2/*.pkl')], ignore_index=True)
A['anyln'] = A[['fort', 'gate', 'h4sw', 'd1sw']].any(axis=1)
COND = {'そのまま': lambda d: d.R == d.R, 'H4ダウ同': lambda d: d.h4maj == 1, 'H4仮ダウ同': lambda d: d.h4prov == 1, 'H1ダウ同': lambda d: d.h1maj == 1,
        '日足75上': lambda d: d.d75side == 1, '日足75上向き': lambda d: d.d75slope == 1, '日足20>75': lambda d: d.d2075 == 1,
        'H4傾き<.35': lambda d: d.sl4 < .35, 'H4開き<2.5': lambda d: d.op < 2.5, 'H4伸び<3': lambda d: d.stretch < 3,
        'H1走り<2': lambda d: d.run24 < 2, '抵抗体あり': lambda d: d.anyln, '抵抗体なし': lambda d: ~d.anyln, 'D点数>=2': lambda d: d.dscore >= 2,
        '日足75上向き+H1ダウ同': lambda d: (d.d75slope == 1) & (d.h1maj == 1), '日足75上向き+抵抗体なし': lambda d: (d.d75slope == 1) & ~d.anyln}
PER = ['anc', 'old', 'p']; NM = {'anc': '06-16', 'old': '16-21', 'p': '21-26'}
def tm(x):
    k = max(1, int(len(x) * .05)); return x.sort_values().iloc[:-k].mean()
rows = []
for (s, ea), g in A.groupby(['sym', 'ea']):
    for cn, f in COND.items():
        r = dict(通貨=s, EA=ea, 条件=cn); good = 0
        for p in PER:
            d = g[g.per == p]; d = d[f(d)].R
            r[NM[p]] = f"{d.mean():+.2f}/{tm(d):+.2f}({len(d)})" if len(d) >= 5 else f'({len(d)})'
            good += int(len(d) >= 10 and d.mean() > 0 and tm(d) > 0)
        d = g[f(g)]; r['全'] = f"{d.R.mean():+.2f}/{tm(d.R):+.2f}"; r['年R'] = round(d.R.sum() / 20 if s != 'CADJPY' else d.R.sum() / 18, 1); r['合格'] = good
        rows.append(r)
R = pd.DataFrame(rows); R.to_pickle('c_table.pkl')
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 500)
sel = sys.argv[1] if len(sys.argv) > 1 else 'base'
if sel == 'base':
    print(R[R.条件 == 'そのまま'].to_string(index=False))
else:
    print(R[R.合格 == 3].to_string(index=False))
