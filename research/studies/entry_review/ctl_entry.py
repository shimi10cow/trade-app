"""Best entry for environments A / B, judged inside the correction (not only after the correction-TL break).
Correction state on M15 (buy; sell mirrored by flipping prices): A = highest high of the last 96 M15 bars (at least 3 bars back),
correction low = lowest low after A, depth = (A - low) / (A - impulse low of the 96 bars before A); a correction needs >= 1 ATR(M15).
Environment at the trigger (closed bars): A = no TL-break avoidance & D1 SMA20 not yet beyond SMA75 the trade way;  B = no TL-break avoidance & depth < 0.32.
Triggers: E1 M15 Dow turn (close above the last confirmed M15 swing high inside the correction)  E2 M15 stoch (14,3,3) cross from < 20
          E3 H1 stoch (14,3,3) cross from < 25 (at the H1 close)  E4 correction-TL break (the round-1 timing)
Stops: P1 correction low - 0.2 ATR(H1)   P2 correction low - 1.0 ATR(H1)   P3 entry - 1.5 ATR(H4)
Exits: X1 H1 swing trail from +1R   X2 M15 swing trail from +2R   X3 H4 swing trail from +1R;  20 days max.  One entry per correction per trigger, one position per side.
python3 ctl_entry.py SYM"""
import sys, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import tl_avoid as V                                   # AV masks (H1 index), sig_grid frames
from sig_grid import H1, d1, sym
from rvlib import bars
from ctl_bt import SPREAD, atr
from numpy.lib.stride_tricks import sliding_window_view as swv
m = bars(sym); n = len(m); T15 = (m.index + pd.Timedelta(minutes=15)).values
iH1 = np.searchsorted(H1.index.values + np.timedelta64(1, 'h'), T15, side='right') - 1       # last closed H1 bar
a1 = atr(H1); a1.index = a1.index + pd.Timedelta(hours=1); A1 = a1.reindex(m.index + pd.Timedelta(minutes=15), method='ffill').values
H4 = m.resample('4h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
a4 = atr(H4); a4.index = a4.index + pd.Timedelta(hours=4); A4 = a4.reindex(m.index + pd.Timedelta(minutes=15), method='ffill').values
d1gap = d1.ma20.values - d1.ma75.values
h1end = np.zeros(n, bool); h1end[1:] = iH1[1:] != iH1[:-1]                                     # this M15 bar closes an H1 bar
def stoch(h, l, c):
    lo = pd.Series(l).rolling(14).min(); hi = pd.Series(h).rolling(14).max(); K = (100 * (pd.Series(c) - lo) / (hi - lo)).rolling(3).mean(); return K.values, K.rolling(3).mean().values
def swings_tf(h, l, idx_close, k=2):                    # confirmed swing lows (for trailing a buy in flipped space): (time available, price)
    N = len(l); pl = np.zeros(N, bool)
    for i in range(k, N - k): pl[i] = l[i] <= l[i - k:i + k + 1].min()
    il = np.where(pl)[0]; return idx_close[np.minimum(il + k, N - 1)], l[il]
def side_data(s):
    hi, lo, cl = (m.h.values, m.l.values, m.c.values) if s > 0 else (-m.l.values, -m.h.values, -m.c.values)
    X1 = pd.DataFrame({'h': hi, 'l': lo, 'c': cl}, index=m.index)
    agg = {'h': 'max', 'l': 'min', 'c': 'last'}; Xh = X1.resample('1h').agg(agg).dropna(); X4 = X1.resample('4h').agg(agg).dropna()
    K15, D15 = stoch(hi, lo, cl); Kh, Dh = stoch(Xh.h.values, Xh.l.values, Xh.c.values)
    Kh15 = np.where(iH1 >= 0, Kh[np.clip(iH1, 0, None)], np.nan); Dh15 = np.where(iH1 >= 0, Dh[np.clip(iH1, 0, None)], np.nan)
    Kh15p = np.where(iH1 >= 1, Kh[np.clip(iH1 - 1, 0, None)], np.nan); Dh15p = np.where(iH1 >= 1, Dh[np.clip(iH1 - 1, 0, None)], np.nan)
    sw = {'X1': swings_tf(Xh.h.values, Xh.l.values, (Xh.index + pd.Timedelta(hours=1)).values),
          'X2': swings_tf(hi, lo, T15), 'X3': swings_tf(X4.h.values, X4.l.values, (X4.index + pd.Timedelta(hours=4)).values)}
    return hi, lo, cl, K15, D15, Kh15, Dh15, Kh15p, Dh15p, sw
def run():
    out = []
    for s in (1, -1):
        hi, lo, cl, K15, D15, Kh, Dh, Khp, Dhp, sw = side_data(s)
        W = 96; win = swv(hi, W - 3)                                                   # window [t-96, t-4]
        av = np.array([bool(V.AV[s]['H4'][i] | V.AV[s]['D1'][i]) if i >= 0 else True for i in iH1])
        envA = (~av) & (s * d1gap[np.clip(iH1, 0, None)] < 0)
        at15 = pd.Series(np.maximum(hi - lo, np.abs(hi - np.r_[cl[0], cl[:-1]]))).rolling(14).mean().values
        ph = np.zeros(n, bool)
        for i in range(2, n - 2): ph[i] = hi[i] >= hi[i - 2:i + 3].max()
        last_sh = np.full(n, np.nan); last_sh_i = np.full(n, -1); cur = np.nan; ci = -1
        for t in range(n):                                                              # last swing high confirmed by bar t
            if t >= 2 and ph[t - 2]: cur = hi[t - 2]; ci = t - 2
            last_sh[t] = cur; last_sh_i[t] = ci
        used = {}; busy = -1
        for t in range(W + 100, n - 1):
            a = t - W + int(np.argmax(win[t - W]))
            imp_lo = lo[max(0, a - W):a + 1].min(); c_lo_i = a + 1 + int(np.argmin(lo[a + 1:t + 1])) if t > a else a; c_lo = lo[c_lo_i]
            if hi[a] - c_lo < at15[t] or hi[a] - imp_lo <= 0: continue
            depth = (hi[a] - c_lo) / (hi[a] - imp_lo)
            trig = {}
            if last_sh_i[t] > c_lo_i - 30 and last_sh[t] < hi[a] and cl[t] > last_sh[t] and cl[t - 1] <= last_sh[t]: trig['E1'] = True
            if K15[t - 1] < 20 and K15[t] > D15[t] and K15[t - 1] <= D15[t - 1]: trig['E2'] = True
            if h1end[t] and Khp[t] < 25 and Kh[t] > Dh[t] and Khp[t] <= Dhp[t]: trig['E3'] = True
            # E4: correction TL from A tangent to later swing highs, first close above
            piv = np.where(ph[a + 1:t - 1])[0] + a + 1
            if len(piv):
                sl_ = (hi[piv] - hi[a]) / (piv - a); kk = sl_.max()
                if kk < 0 and cl[t] > hi[a] + kk * (t - a) and cl[t - 1] <= hi[a] + kk * (t - 1 - a): trig['E4'] = True
            if not trig: continue
            for env, ok in (('A', envA[t]), ('B', (not av[t]) and depth < 0.32)):
                if not ok: continue
                for e in trig:
                    if used.get((env, e)) == a: continue
                    used[(env, e)] = a
                    out.append(dict(s=s, t=t, env=env, trig=e, a=a, c_lo=c_lo, en=cl[t] + SPREAD[sym]))
        globals()[f'SIDE{s}'] = (hi, lo, cl, sw)
    return pd.DataFrame(out)
def sim(sig):
    res = []
    for (env, e), G in sig.groupby(['env', 'trig']):
        for pn in ('P1', 'P2', 'P3'):
            for xn in ('X1', 'X2', 'X3'):
                busy = {1: -1, -1: -1}
                for r in G.sort_values('t').itertuples():
                    if r.t <= busy[r.s]: continue
                    hi, lo, cl, sw = globals()[f'SIDE{r.s}']; lt, lp = sw[xn]
                    sl = r.c_lo - 0.2 * A1[r.t] if pn == 'P1' else r.c_lo - 1.0 * A1[r.t] if pn == 'P2' else r.en - 1.5 * A4[r.t]
                    R = r.en - sl
                    if not R > 0: continue
                    act = 2.0 if xn == 'X2' else 1.0; best = 0; stop = sl; k = r.t + 1; end = min(n - 1, r.t + 20 * 96); ex = None
                    while k <= end:
                        if lo[k] <= stop: ex = stop; break
                        best = max(best, (hi[k] - r.en) / R)
                        if best >= act:
                            q = np.searchsorted(lt, T15[k], side='right') - 1
                            if q >= 0 and lp[q] < cl[k] and lp[q] > stop: stop = lp[q]
                        k += 1
                    if ex is None: ex = cl[min(k, n - 1)]
                    busy[r.s] = k
                    res.append(dict(sym=sym, env=env, trig=e, stop=pn, exit=xn, te=pd.Timestamp(T15[r.t]), s=r.s, R=(ex - r.en) / R, risk=R * 1e4))
    return pd.DataFrame(res)
if __name__ == '__main__':
    import os
    S = run()
    if os.environ.get('ONLY'): S = S[S.trig == os.environ['ONLY']]
    print(sym, 'signals', len(S), S.groupby(['env', 'trig']).size().to_dict())
    T = sim(S)
    if os.environ.get('ONLY'): T = pd.concat([pd.read_pickle(f'{sym}_entry_trades.pkl').query('trig != @os.environ["ONLY"]'), T])
    T.to_pickle(f'{sym}_entry_trades.pkl'); print('saved', len(T))
