# 12/27 picks for the B・C check (clean env, as rangebc.py): per TF 10 entries with B >= BMIN and C <= CMAX, spread over the years
#  (one per stretch, hold-out years left out), with that TF's wave points of the window. → results/bc_pick.json (read by mkbc.py).
import json, os, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves')); sys.path.insert(0, HERE)
import vnow, pagetime
ER = os.path.join(HERE, '..'); yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
BMIN = int(os.environ.get('BMIN', '3')); CMAX = float(os.environ.get('CMAX', '0.25'))
R = [x for x in json.load(open(f'{ER}/results/wide_std/range_bc.json')) if yr(x['te']) not in HO]
out = []
for tf in ('D1', 'H4'):
    s = sorted([x for x in R if x['bc'][tf]['B'] >= BMIN and x['bc'][tf]['C'] is not None and x['bc'][tf]['C'] <= CMAX], key=lambda x: x['te'])
    print(tf, '該当', len(s), 'of', len(R))
    pick = []; last = -10**12
    for x in s[::max(1, len(s) // 10)]:
        if x['te'] - last > 30 * 1440: pick.append(x); last = x['te']
    for x in pick[:10]:
        te = x['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now, upto='H4'); g = x['bc'][tf]
        out.append(dict(tf=tf, te=te, v=x['v'], g=g, M=[m for m in S[tf] if m['t'] >= g['t0'] - 20 * {'D1': 1440, 'H4': 240}[tf]]))
json.dump(out, open(f'{ER}/results/bc_pick.json', 'w'), ensure_ascii=False); print('pick', len(out))
