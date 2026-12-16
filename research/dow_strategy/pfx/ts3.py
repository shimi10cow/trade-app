"""Stagnation -> stop to H1 / M15 swings, for the adopted mid-trend EAs (user 2026-12-16). Runs the live EA function
(registry) on each period, then overlays: after N M15 bars, if the best move < X R (X=99: always), the stop goes beyond the
latest confirmed swing of tf (dsc buffer) and follows each new one. Only bars before the EA's own exit bar are used."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
ROOT = Path('/home/user/trade-app'); sys.path.insert(0, str(ROOT))
from mt5_ea.live.core import Frames
from mt5_ea.live.env import Env
from mt5_ea.live.registry import BY_KEY
from mt5_ea.live.eas import dsc
import run_p, run_p2, run_old, run_anc
OUT = Path(__file__).parent / 'ts3'; OUT.mkdir(exist_ok=True)
NS = [0, 16, 32, 48]; XS = [0.5, 1.0, 99]; TFS = ['H1', 'M15']
M15 = np.timedelta64(15, 'm')

def main(key, tag):
    sym = key.split('@')[1]; mod = {'p': run_p2 if key[0] == 'D' and key[1] != 'L' else run_p, 'old': run_old, 'anc': run_anc}[tag]
    m = mod.load(sym); F = Frames(m, mod.START); cx = dsc._Ctx(F)
    tr = pd.DataFrame(BY_KEY[key].run(F, Env(F.m15_all))['trades'])
    tr = tr[pd.to_datetime(tr.t) >= mod.START].reset_index(drop=True)
    if 'sl0' not in tr.columns: tr['sl0'] = tr['stop0']
    TM, MH, ML, MC = cx.TM, cx.MH, cx.ML, cx.MC; cost = run_p.PIPS[sym] * 1e-4
    piv = {}
    for tf in TFS:
        P = cx.raw[tf]
        for kd in ('lo', 'hi'):
            i = np.nonzero(P[1] == kd)[0]; i = i[np.argsort(P[0][i], kind='stable')]; piv[(tf, kd)] = (P[0][i], P[2][i])
    h1 = m.set_index('t').resample('1h').agg(dict(h='max', l='min', c='last')).dropna()
    a1 = (h1.h - h1.l).rolling(14).mean(); run = h1.c - h1.c.shift(24)
    h4 = F.h4; s75 = h4.c.rolling(75).mean().to_numpy(); c4 = h4.c.to_numpy()
    rows = []
    for x in tr.itertuples():
        s = int(x.side); te = np.datetime64(pd.Timestamp(x.t) + pd.Timedelta(minutes=15))
        q0 = int(np.searchsorted(TM, te)); qe = int(np.searchsorted(TM, np.datetime64(pd.Timestamp(x.exit_t))))
        ent = x.entry; risk = s * (ent - x.sl0)
        if not risk > 0: continue
        k = int(np.searchsorted(cx.C4, te, side='right')) - 1; A = cx.a4[k]
        k1 = h1.index.searchsorted(pd.Timestamp(te) - pd.Timedelta(hours=1), side='right') - 1
        R0 = s * (x.exit - ent) / risk - cost / risk
        r = dict(key=key, tag=tag, t=x.t, side=s, R=R0, run24=run.iat[k1] * s / a1.iat[k1], stretch=(c4[k] - s75[k]) * s / A,
                 risk4=risk / A, bars=qe - q0)
        kd = 'lo' if s > 0 else 'hi'
        for tf in TFS:
            av, pr = piv[(tf, kd)]
            for N in NS:
                for X in XS:
                    R2 = R0; best = -9; st = None
                    for q in range(q0, qe):
                        if st is not None and ((ML[q] <= st) if s > 0 else (MH[q] >= st)):
                            R2 = s * (st - ent) / risk - cost / risk; break
                        best = max(best, s * ((MH[q] if s > 0 else ML[q]) - ent) / risk)
                        if q - q0 + 1 >= N and (st is not None or best < X):
                            j = int(np.searchsorted(av, TM[q] + M15, side='right')) - 1
                            if j >= 0:
                                cand = pr[j] - s * dsc.BUF[tf] * A
                                if s * (cand - x.sl0) > 0 and s * (MC[q] - cand) > 0 and (st is None or s * (cand - st) > 0):
                                    st = cand
                    r[f'R_{tf}_{N}_{X}'] = R2
        rows.append(r)
    f = pd.DataFrame(rows); f.to_pickle(OUT / f'{key.replace("@", "_")}_{tag}.pkl')
    print(key, tag, len(f), f'{f.R.mean():+.3f}' if len(f) else '', flush=True)

if __name__ == '__main__':
    tag = sys.argv[1]
    for k in sys.argv[2:]:
        try: main(k, tag)
        except Exception as ex: print(k, tag, 'ERR', repr(ex)[:200], flush=True)
