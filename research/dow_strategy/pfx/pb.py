"""Pullback entry study (user 2026-12-18), broker-time data (brk.py), 3 periods.
A 'lim': after the signal, a limit at entry - x * (entry - stop); filled within W hours (before the EA's own exit) -> entry there,
same stop, same exit price (simplification); not filled -> no trade. B 'cut': enter as now; if price comes back x * risk within W
hours (before the exit) -> out there. Bars after the entry bar only."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import brk; brk.install()
import numpy as np, pandas as pd, ts7
from mt5_ea.live.core import Frames
from mt5_ea.live.env import Env
from mt5_ea.live.registry import BY_KEY
OUT = Path(__file__).parent / 'pb'; OUT.mkdir(exist_ok=True)
XS = [0.2, 0.382, 0.5, 0.618]; WS = [24, 48]
def main(key, tag):
    sym = key.split('@')[1]; mod = ts7.LOADERS[tag]; m = mod.load(sym)
    if not len(m): return
    F = Frames(m, mod.START); tr = pd.DataFrame(BY_KEY[key].run(F, Env(F.m15_all))['trades'])
    if not len(tr): return
    tc = [c for c in ('t', 'time', 'entry_t') if c in tr][0]; tr['t0'] = pd.to_datetime(tr[tc]); tr = tr[tr.t0 >= mod.START].reset_index(drop=True)
    sl = tr['sl0'] if 'sl0' in tr else (tr['stop0'] if 'stop0' in tr else tr['sl'])
    T = m.t.values; H = m.h.values; L = m.l.values; cost = ts7.PIPS[sym] * 1e-4; rows = []
    for i, x in tr.iterrows():
        s = int(x.side); E = x.entry; S0 = sl.iloc[i]; r = s * (E - S0); te = pd.Timestamp(x.exit_t)
        if not r > 0: continue
        base = s * (x.exit - E) / r - cost / r
        a = np.searchsorted(T, np.datetime64(x.t0 + pd.Timedelta(minutes=15))); row = dict(key=key, tag=tag, t=x.t0, side=s, base=base)
        for W in WS:
            b = np.searchsorted(T, np.datetime64(min(x.t0 + pd.Timedelta(hours=W), te)))
            # back = how far (in R) price came back against the entry within the window
            back = -9 if b <= a else ((E - L[a:b].min()) / r if s == 1 else (H[a:b].max() - E) / r)
            for X in XS:
                Lp = E - s * X * r; rn = r * (1 - X)
                row[f'lim{X}_{W}'] = (s * (x.exit - Lp) / rn - cost / rn) if back >= X else np.nan
                row[f'cut{X}_{W}'] = (-X - cost / r) if back >= X else base
        rows.append(row)
    pd.DataFrame(rows).to_pickle(OUT / f'{key.replace("@", "_")}_{tag}.pkl'); print(key, tag, len(rows), flush=True)
if __name__ == '__main__':
    for k in sys.argv[2:]:
        for t in sys.argv[1].split(','):
            if not (OUT / f'{k.replace("@", "_")}_{t}.pkl').exists(): main(k, t)
