import pandas as pd, numpy as np, glob
N = pd.concat([pd.read_pickle(f) for f in glob.glob('pL_*.pkl')], ignore_index=True); N['per'] = '直近'
O = pd.concat([pd.read_pickle(f) for f in glob.glob('oldL_*.pkl')], ignore_index=True); O['per'] = '前'
A = pd.concat([N, O], ignore_index=True)
A['anyln'] = A[['fort', 'gate', 'h4sw', 'd1sw']].any(axis=1)
C = {'そのまま': lambda d: d.R == d.R,
     '何かの線で反発': lambda d: d.anyln, '線なし': lambda d: ~d.anyln,
     '砦': lambda d: d.fort, '出入口': lambda d: d.gate, 'H4山谷': lambda d: d.h4sw, '日足山谷': lambda d: d.d1sw,
     'D帯(山谷2つ以上)': lambda d: d.dband >= 2, 'D点数>=2': lambda d: d.dscore >= 2, 'H4推進線': lambda d: d.imp4, '日足推進線': lambda d: d.impd,
     'D点数>=2+日足75上向き': lambda d: (d.dscore >= 2) & (d.d75slope == 1),
     '線で反発+日足75上向き': lambda d: d.anyln & (d.d75slope == 1)}
def cell(d):
    if len(d) < 8: return f'({len(d)})'
    k = max(1, int(len(d) * .05)); tr = d.R.sort_values().iloc[:-k].mean()
    return f"{d.R.mean():+.2f}/{tr:+.2f}({len(d)})"
pd.set_option('display.width', 300); pd.set_option('display.max_columns', 30)
for per in ('直近', '前'):
    rows = []
    for k, f in C.items():
        r = {'条件': k}
        for s in sorted(A.sym.unique()):
            d = A[(A.sym == s) & (A.per == per)]; r[s] = cell(d[f(d)])
        d = A[A.per == per]; r['全体'] = cell(d[f(d)])
        rows.append(r)
    print(f'== {per}5年  平均R/上位5%除く(回数) =='); print(pd.DataFrame(rows).set_index('条件').to_string()); print()
