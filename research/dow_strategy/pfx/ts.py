"""Time-based stop tightening for trades entered after an extension (user idea 2026-12-16).
Overlay on the EA's own trades: after N M15 bars, if the best move so far < X R, the stop goes to -Y R."""
import sys, pickle
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import run_p, run_old, run_anc
OUT = Path(__file__).parent
NS = [16, 32, 48, 96, 192]          # 4h, 8h, 12h, 1d, 2d
XS = [0.5, 1.0]
YS = [0.5, 0.3, 0.0]

def main(ea, sym, tag, cost_pips):
    mod = {'p': run_p, 'old': run_old, 'anc': run_anc}[tag]
    m = mod.load(sym)
    pre = {'T2': 't', 'P': ''}[ea]
    tr = pd.read_pickle(OUT / f'{pre}{tag}_{sym}.pkl').reset_index(drop=True)
    TM = m.t.to_numpy(); H = m.h.to_numpy(); L = m.l.to_numpy(); C = m.c.to_numpy(); cost = cost_pips * 1e-4
    h1 = m.set_index('t').resample('1h').agg(dict(h='max', l='min', c='last')).dropna()
    a1 = (h1.h - h1.l).rolling(14).mean(); run = (h1.c - h1.c.shift(24))
    h4 = m.set_index('t').resample('4h').agg(dict(h='max', l='min', c='last')).dropna(); a4 = (h4.h - h4.l).rolling(14).mean()
    rows = []
    for x in tr.itertuples():
        s = int(x.side); te = pd.Timestamp(x.t) + pd.Timedelta(minutes=15)
        q0 = int(np.searchsorted(TM, np.datetime64(te))); qe = int(np.searchsorted(TM, np.datetime64(pd.Timestamp(x.exit_t))))
        risk = s * (x.entry - x.sl0)
        k1 = h1.index.searchsorted(te - pd.Timedelta(hours=1), side='right') - 1
        k4 = h4.index.searchsorted(te - pd.Timedelta(hours=4), side='right') - 1
        r = dict(sym=sym, tag=tag, t=x.t, side=s, R=x.R, run24=run.iat[k1] * s / a1.iat[k1], risk4=risk / a4.iat[k4], stretch=x.stretch,
                 bars=qe - q0)
        fav = (H[q0:qe + 1] - x.entry) * s / risk if s > 0 else (x.entry - L[q0:qe + 1]) / risk
        adv = (L[q0:qe + 1] - x.entry) / risk if s > 0 else (x.entry - H[q0:qe + 1]) / risk      # worst R reached on each bar
        mfe = np.maximum.accumulate(fav) if len(fav) else fav
        for N in NS:
            r[f'mfe{N}'] = mfe[min(N, len(mfe)) - 1] if len(mfe) else 0
            r[f'alive{N}'] = int(qe - q0 > N)
            for X in XS:
                for Y in YS:
                    R2 = x.R
                    if qe - q0 > N and mfe[N - 1] < X:
                        cN = (C[q0 + N - 1] - x.entry) * s / risk
                        if cN <= -Y:
                            R2 = cN - cost / risk                       # already beyond the new stop: out at that close
                        else:
                            hit = np.nonzero(adv[N:qe - q0] <= -Y)[0]     # bars before the original exit bar
                            if len(hit) or x.R < -Y:
                                R2 = -Y - cost / risk
                    r[f'R_{N}_{X}_{Y}'] = R2
        rows.append(r)
    f = pd.DataFrame(rows); f['ea'] = ea
    f.to_pickle(OUT / f'ts_{ea}_{tag}_{sym}.pkl'); print(ea, tag, sym, len(f), f'{f.R.mean():+.3f}', flush=True)

if __name__ == '__main__':
    ea, sym, cp = sys.argv[1], sys.argv[2], float(sys.argv[3])
    for tag in sys.argv[4:]:
        main(ea, sym, tag, cp)
