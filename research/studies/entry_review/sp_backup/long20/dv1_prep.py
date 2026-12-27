"""Discretion EA v1 - preparation (EURUSD 2003-2026, server time).
Uses the existing, user-calibrated definitions:
  swings = research/env_recognition/pivots.py (1.9 x ATR7, all TFs), Dow = dow_trend.run (major + provisional).
Per TF (H4 / H1 / M15) stores per-bar arrays: major trend, provisional trend, and the H4 event list
(breakouts, reversals, confirmed swing highs/lows).  Long TFs are run in overlapping chunks (warm-up 3000 bars)
so that the pure-python Dow machine stays fast; the state re-synchronises well inside the warm-up.
Output: dv1_dow.pkl"""
import sys, pickle, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/trade-app')
from research.env_recognition import dow_trend as DT

SP = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
m = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl')
agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
F = {'M15': m,
     'H1': m.resample('1h').agg(agg).dropna(),
     'H4': m.resample('4h').agg(agg).dropna()}
TV = {-1: -1, None: 0, 'up': 1, 'down': -1}


def run_chunks(df, chunk, warm=3000):
    n = len(df); maj = np.zeros(n, np.int8); prv = np.zeros(n, np.int8)
    ev = []
    s0 = 0
    while s0 < n:
        a = max(0, s0 - warm); b = min(n, s0 + chunk)
        r = DT.run(df.iloc[a:b], None)
        mb = np.array([TV[t] for t, _ in r['bars']], np.int8); pb = np.array([TV[t] for t, _ in r['prov_bars']], np.int8)
        maj[s0:b] = mb[s0 - a:]; prv[s0:b] = pb[s0 - a:]
        for e in r['all_events']:
            g = e['idx'] + a
            if s0 <= g < b:
                x = dict(e); x['idx'] = g
                for k in ('anchor', 'broken_anchor', 'prot_anchor', 'ref_anchor'):
                    if x.get(k) is not None: x[k] = x[k] + a
                ev.append(x)
        print(df.index[s0], flush=True) if chunk < 100000 else None
        s0 = b
    return maj, prv, ev


out = {}
for tf, ch in (('H4', 10 ** 9), ('H1', 30000), ('M15', 30000)):
    maj, prv, ev = run_chunks(F[tf], ch)
    out[tf] = dict(index=F[tf].index, maj=maj, prv=prv, ev=[e for e in ev if e['machine'] in ('pivot', 'major')] if tf == 'H4' else [])
    print(tf, len(F[tf]), 'up share', (maj == 1).mean().round(2), flush=True)
pickle.dump(out, open('dv1_dow.pkl', 'wb'))
