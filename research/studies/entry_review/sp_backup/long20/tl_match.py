import sys, json, glob, numpy as np, pandas as pd
from rvlib import bars, server_to_jst_min
from hull_tl import hull_tl
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
for tfn, rule, Ls in (('H4', '4h', (20, 30, 45, 60, 90)), ('D1', '1D', (20, 30, 45, 60))):
    X = m.resample(rule).agg(agg).dropna(); tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); X['atr'] = tr.rolling(14).mean()
    tjx = server_to_jst_min(X.index)
    U = []
    for f in glob.glob(f'dbdump/areas/{sym}-*.json'):
        o = json.load(open(f)); U += [x for x in o.get('data', o)['objs'] if x['type'] == 't' and x.get('tf') == tfn]
    for L in Ls:
        H = {s: hull_tl(X, L, s) for s in (1, -1)}; r = []
        for x in U:
            (ta, pa), (tb, pb) = sorted([(x['t1'], x['p1']), (x['t2'], x['p2'])]); s = 1 if pb > pa else -1
            idx = np.where((tjx >= tb) & (tjx <= tb + (5 if tfn == 'H4' else 15) * 1440))[0]
            u = pa + (pb - pa) * (tjx[idx] - ta) / (tb - ta); v = H[s][0][idx]
            r.append(np.mean(np.abs(v - u) <= 0.5 * X.atr.values[idx]))
        r = np.array(r); print(f'{tfn} L={L:3d}: 平均一致率 {r.mean():.2f}  ほぼ一致(>50%) {(r > .5).sum()}/{len(r)}')
