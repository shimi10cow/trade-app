"""20-year candidate table: every H1 / M15 correction-TL break (ctl_events, both sides) with R (stop = corr. low - 1 ATR(H1), exit v3.1),
the daily-leg extension, and the area label (2021-12..).  Run in long20.  python3 cand.py EURUSD -> EURUSD_cand.pkl"""
import sys, io, contextlib; sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import redo3 as R3
WS = R3.WS; CE = WS.CE; n = CE.n; T15 = CE.T15; A1 = CE.A1; H4 = R3.H4; iH4 = R3.iH4; SPR = CE.SPREAD['EURUSD']
E = pd.read_pickle('EURUSD_ctl.pkl').reset_index(drop=True)
t15 = np.searchsorted(T15, E.te.values); assert (T15[np.clip(t15, 0, n - 1)] == E.te.values).mean() > 0.99
E['t'] = np.clip(t15, 0, n - 1)
# daily leg: lowest low (side-adjusted) since the last closed D1 close on the other side of D1 SMA20 (max 120 days)
D1 = CE.m.resample('1D').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna(); D1 = D1[D1.index.dayofweek < 5]
dA = CE.atr(D1).values if hasattr(CE.atr(D1), 'values') else CE.atr(D1); ma = D1.c.rolling(20).mean().values
dEnd = (D1.index + pd.Timedelta(days=1)).values
def sim(s, t, en, sl, ext=4, minR=4):
    hi, lo, cl, sw = WS.SD[s][0], WS.SD[s][1], WS.SD[s][2], WS.SD[s][9]; R = en - sl
    mh = H4.ma20.values if s > 0 else -H4.ma20.values; at4 = H4.atr.values
    best = 0; st = sl; k = t + 1; end = min(n - 1, t + 20 * 96); swk = None; ex = None
    while k <= end:
        if lo[k] <= st: ex = st; break
        best = max(best, (hi[k] - en) / R)
        if swk is None and best >= minR and iH4[k] >= 0 and cl[k] - mh[iH4[k]] > ext * at4[iH4[k]]: swk = k
        if best >= 1.0:
            lt, lp = sw['X1' if swk is not None else 'X3']; q = np.searchsorted(lt, T15[k], side='right') - 1
            if q >= 0 and lp[q] < cl[k] and lp[q] > st: st = lp[q]
        k += 1
    if ex is None: ex = cl[min(k, n - 1)]
    return (ex - en) / R, best
out = []
for r in E.itertuples():
    s, t = r.s, r.t; cl = WS.SD[s][2]; en = cl[t] + SPR; low = r.low     # low is side-adjusted (flipped for sells)
    sl = low - 1.0 * A1[t]
    if not en - sl > 0: out.append((np.nan, np.nan, np.nan, np.nan)); continue
    R, mfe = sim(s, t, en, sl)
    j = np.searchsorted(dEnd, T15[t], side='right') - 1                   # last closed D1 bar
    c_ = D1.c.values if s > 0 else -D1.c.values; m_ = ma if s > 0 else -ma; l_ = D1.l.values if s > 0 else -D1.h.values
    j0 = j
    while j0 > max(0, j - 120) and not (c_[j0] < m_[j0]): j0 -= 1
    leg = l_[j0:j + 1].min() if j >= j0 else np.nan
    out.append((R, mfe, (en - leg) / dA[j] if j >= 0 and dA[j] > 0 else np.nan, (en - sl) * 1e4))
E[['R', 'mfe', '日足_伸び', '損切りpips']] = pd.DataFrame(out, index=E.index)
E['期'] = pd.cut(pd.DatetimeIndex(E.te).year, [2002, 2007, 2012, 2018, 2027], labels=['03-07', '08-12', '13-18', '19-26'])
E.to_pickle('EURUSD_cand.pkl')
print(E.groupby(['tf', '期'], observed=False).R.agg(['size', 'mean', lambda v: (v > 0).mean()]).round(2).to_string())
print('precision (2021-12..)', E[E.in_win].groupby('tf').ok.mean().round(2).to_dict())
