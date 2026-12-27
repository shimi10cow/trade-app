# helper for mkrg.py, run in a clean env (the same as rangelab.py): picks the 20 entries and stores each box and that TF's wave points.
import json, os, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves')); sys.path.insert(0, HERE)
import vnow, pagetime, rangelab
ER = os.path.join(HERE, '..'); yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
R = [x for x in json.load(open(f'{ER}/results/wide_std/range.json')) if yr(x['te']) not in HO]
P = []
for tf in ('D1', 'H4'):
    for st_name, kk in (('レンジ中', 6), ('抜け', 4)):
        ss = sorted([x for x in R if x['rg'][tf]['st'] == st_name], key=lambda x: x['te']); ok = [x for x in ss if x['mfe'] >= 2]; ng = [x for x in ss if x['mfe'] < 2]
        ha = kk // 2; P += [(tf, x) for x in ok[::max(1, len(ok) // ha)][:ha] + ng[::max(1, len(ng) // (kk - ha))][:kk - ha]]
out = []
for tf, x in P:
    te = x['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now, upto='H4'); g = rangelab.lab(S[tf])
    assert g['st'] == x['rg'][tf]['st'], (g, x['rg'][tf])
    out.append(dict(tf=tf, te=te, v=x['v'], g=g, M=[m for m in S[tf] if m['t'] >= g['t0'] - 40 * {'D1': 1440, 'H4': 240}[tf]]))
json.dump(out, open(f'{ER}/results/rg_pick.json', 'w'), ensure_ascii=False); print('pick', len(out))
