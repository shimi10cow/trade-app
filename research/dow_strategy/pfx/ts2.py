"""Stagnation -> stop to H1 swings (user 2026-12-16): after N M15 bars, if the best move < X R, the stop is put beyond
the latest confirmed H1 swing (dsc buffer) and then follows each new H1 swing. Overlay on the EA's own trades."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
ROOT = Path('/home/user/trade-app'); sys.path.insert(0, str(ROOT))
from mt5_ea.live.core import Frames
from mt5_ea.live.eas import dsc
import run_p, run_old, run_anc
OUT = Path(__file__).parent
NS = [0, 16, 32, 48, 96]; XS = [0.5, 1.0, 99]          # X=99: always (no stagnation test)
M15 = np.timedelta64(15, 'm')

def main(ea, sym, tag, cost_pips, tf='H1'):
    mod = {'p': run_p, 'old': run_old, 'anc': run_anc}[tag]
    m = mod.load(sym); F = Frames(m, mod.START); cx = dsc._Ctx(F)
    base = pd.read_pickle(OUT / f'ts_{ea}_{tag}_{sym}.pkl')[['t', 'run24', 'risk4', 'stretch', 'tag']]
    tr = pd.read_pickle(OUT / f'{"t" if ea == "T2" else ""}{tag}_{sym}.pkl').reset_index(drop=True)
    TM, MH, ML, MC = cx.TM, cx.MH, cx.ML, cx.MC; cost = cost_pips * 1e-4
    piv = {}
    for kd in ('lo', 'hi'):
        P = cx.raw[tf]; i = np.nonzero(P[1] == kd)[0]; i = i[np.argsort(P[0][i], kind='stable')]
        piv[kd] = (P[0][i], P[2][i])          # available time, price
    rows = []
    for x in tr.itertuples():
        s = int(x.side); te = np.datetime64(pd.Timestamp(x.t) + pd.Timedelta(minutes=15))
        q0 = int(np.searchsorted(TM, te)); qe = int(np.searchsorted(TM, np.datetime64(pd.Timestamp(x.exit_t))))
        ent = x.entry; risk = s * (ent - x.sl0); k = int(np.searchsorted(cx.C4, te, side='right')) - 1; A = cx.a4[k]
        kd = 'lo' if s > 0 else 'hi'; av, pr = piv[kd]
        r = dict(t=x.t, R=x.R)
        for N in NS:
            for X in XS:
                R2 = x.R; best = -9; st = None
                for q in range(q0, qe):                       # bars before the original exit bar
                    if st is not None and ((ML[q] <= st) if s > 0 else (MH[q] >= st)):
                        R2 = s * (st - ent) / risk - cost / risk; break
                    best = max(best, s * ((MH[q] if s > 0 else ML[q]) - ent) / risk)
                    if q - q0 + 1 >= N and (st is not None or best < X):
                        j = int(np.searchsorted(av, TM[q] + M15, side='right')) - 1
                        if j >= 0:
                            cand = pr[j] - s * dsc.BUF[tf] * A
                            if s * (cand - x.sl0) > 0 and s * (MC[q] - cand) > 0 and (st is None or s * (cand - st) > 0):
                                st = cand
                r[f'R_{N}_{X}'] = R2
        rows.append(r)
    f = pd.concat([base.reset_index(drop=True), pd.DataFrame(rows).drop(columns='t')], axis=1)
    f.to_pickle(OUT / f'ts2_{ea}_{tag}_{sym}.pkl'); print(ea, tag, sym, len(f), flush=True)

if __name__ == '__main__':
    ea, sym, cp = sys.argv[1], sys.argv[2], float(sys.argv[3])
    for tag in sys.argv[4:]:
        main(ea, sym, tag, cp)
