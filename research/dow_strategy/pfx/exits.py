"""Re-run P trades with D@-style exits: stop trailed to confirmed swings formed after the entry (dsc.run logic)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path('/home/user/trade-app'); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'research'))
from mt5_ea.live.core import Frames
from mt5_ea.live.eas import dsc
import run_p, run_old, run_anc
OUT = Path(__file__).parent
SCH = {'H4': [(0, 'H4')], 'H4_H1@3': [(0, 'H4'), (3, 'H1')], 'H1': [(0, 'H1')], 'H1_M15@5': [(0, 'H1'), (5, 'M15')], 'M15': [(0, 'M15')]}
M15 = np.timedelta64(15, 'm')

def main(sym, tag):
    mod = {'p': run_p, 'old': run_old, 'anc': run_anc}[tag]
    m = mod.load(sym); F = Frames(m, mod.START); cx = dsc._Ctx(F)
    tr = pd.read_pickle(OUT / f'{tag}L_{sym}.pkl')
    TM, MH, ML, MC = cx.TM, cx.MH, cx.ML, cx.MC; last = len(TM) - 1; cost = run_p.PIPS[sym] * 1e-4
    piv = {}
    for tf in ('H4', 'H1', 'M15'):
        P = cx.raw[tf]
        for kd in ('lo', 'hi'):
            i = np.nonzero(P[1] == kd)[0]; o = np.argsort(P[0][i], kind='stable'); i = i[o]
            piv[(tf, kd)] = (P[0][i], P[2][i], P[3][i])
    for nm, sch in SCH.items():
        Rs = []
        for x in tr.itertuples():
            s = int(x.side); te = np.datetime64(pd.Timestamp(x.t) + pd.Timedelta(minutes=15)); q0 = int(np.searchsorted(TM, te))
            ent, st = x.entry, x.sl0; risk = s * (ent - st); k = int(np.searchsorted(cx.C4, te, side='right')) - 1; A = cx.a4[k]
            best = 0.0; ti = 0; ex = None; kd = 'lo' if s > 0 else 'hi'
            for q in range(q0, last + 1):
                if (ML[q] <= st) if s > 0 else (MH[q] >= st):
                    ex = st; break
                best = max(best, s * ((MH[q] if s > 0 else ML[q]) - ent) / risk)
                while ti + 1 < len(sch) and best >= sch[ti + 1][0]: ti += 1
                tf = sch[ti][1]; av, pr, bt = piv[(tf, kd)]
                j = int(np.searchsorted(av, TM[q] + M15, side='right')) - 1
                if j >= 0 and bt[j] >= te - M15:
                    cand = pr[j] - s * dsc.BUF[tf] * A
                    if s * (cand - st) > 0: st = cand
            if ex is None: ex = MC[last]
            Rs.append(s * (ex - ent) / risk - cost / risk)
        tr['R_' + nm] = Rs
    tr.to_pickle(OUT / f'{tag}X_{sym}.pkl'); print(tag, sym, flush=True)

if __name__ == '__main__':
    tag = sys.argv[1]
    for s in sys.argv[2:]: main(s, tag)
