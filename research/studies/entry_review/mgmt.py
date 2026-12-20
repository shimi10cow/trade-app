"""Stop x exit grid over 20 years for 'with the daily trend' correction-TL breaks (D1 DI+ - DI- > 0 and close in the top 30% of the 60-day range).
Stops: S1 = corr. low - 1 ATR(H1);  S2 = corr. low - 0.5 ATR(H4);  S3 = corr. low - 1 ATR(H4).
Exits: T1.5 / T2 / T3 = fixed target (R) or stop;  H1 / H4 = swing trail from +1R;  v31 = H4 trail, H1 after +4R & 4 ATR(H4) from SMA20.  Max 20 days.
Run in long20.  python3 mgmt.py"""
import sys, io, contextlib; sys.path.insert(0, '.'); sys.argv = ['x', 'EURUSD']
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import redo3 as R3
WS = R3.WS; CE = WS.CE; n = CE.n; T15 = CE.T15; A1 = CE.A1; H4 = R3.H4; iH4 = R3.iH4; SPR = CE.SPREAD['EURUSD']
A4 = np.where(iH4 >= 0, H4.atr.values[np.clip(iH4, 0, None)], np.nan)
E = pd.read_pickle('EURUSD_cand2.pkl'); E = E[E.R.notna()]
X = E[(E.D1_DI差 > 0) & (E.D1_位置60 > 0.7)].reset_index(drop=True)
def sim(s, t, en, sl, ex):
    hi, lo, cl, sw = WS.SD[s][0], WS.SD[s][1], WS.SD[s][2], WS.SD[s][9]; R = en - sl
    mh = H4.ma20.values if s > 0 else -H4.ma20.values; at4 = H4.atr.values
    tg = en + float(ex[1:]) * R if ex[0] == 'T' else None
    best = 0; st = sl; k = t + 1; end = min(n - 1, t + 20 * 96); swk = None
    while k <= end:
        if lo[k] <= st: return (st - en) / R
        if tg is not None and hi[k] >= tg: return (tg - en) / R
        best = max(best, (hi[k] - en) / R)
        if tg is None:
            if ex == 'v31' and swk is None and best >= 4 and iH4[k] >= 0 and cl[k] - mh[iH4[k]] > 4 * at4[iH4[k]]: swk = k
            if best >= 1.0:
                key = 'X1' if (ex == 'H1' or swk is not None) else 'X3'; lt, lp = sw[key]; q = np.searchsorted(lt, T15[k], side='right') - 1
                if q >= 0 and lp[q] < cl[k] and lp[q] > st: st = lp[q]
        k += 1
    return (cl[min(k, n - 1)] - en) / R
rows = []
for tf in ('H1', 'M15'):
    Y = X[X.tf == tf]
    for sn in ('S1', 'S2', 'S3'):
        for ex in ('T1.5', 'T2', 'T3', 'H1', 'H4', 'v31'):
            R = []
            for r in Y.itertuples():
                en = WS.SD[r.s][2][r.t] + SPR; sl = r.low - {'S1': A1[r.t], 'S2': 0.5 * A4[r.t], 'S3': A4[r.t]}[sn]
                R.append(sim(r.s, r.t, en, sl, ex) if en - sl > 0 else np.nan)
            Y2 = Y.assign(RR=R); g = Y2.groupby('期', observed=False).RR.mean()
            rows.append(dict(tf=tf, 損切り=sn, 決済=ex, 回数_年=round(len(Y) / 23.6), 勝率=round((Y2.RR > 0).mean() * 100), 平均R=round(Y2.RR.mean(), 2),
                             **{p: round(g[p], 2) for p in ('03-07', '08-12', '13-18', '19-26')}))
    print(pd.DataFrame([r for r in rows if r['tf'] == tf]).to_string(index=False), flush=True)
pd.DataFrame(rows).to_pickle('EURUSD_mgmt.pkl')
