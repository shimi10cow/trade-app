"""Feedback from the 14 review pairs: out-of-area entries were mostly LATE (the H4 wave had already run) or had a higher-TF level just ahead.
Features for every A/B M15-stoch signal (ctl_entry.run, buy side; sells mirrored), all known at the entry bar:
  wave   : H4番目 = consecutive higher H4 swing lows (1 = first leg after the H4 turn);  伸び_H4ATR = entry - last confirmed H4 swing low;
           押し回数 = M15 correction breaks (ctl_events) of this side since that swing low (0 = first pullback of the leg)
  room   : 余地_R = distance to the nearest D1 swing level ahead (last 250 days) / risk (P2 stop);  余地_D1ATR
  daily  : 日足MA = sign of D1 SMA20 - SMA75 the trade way;  日足ダウ = +1 HH&HL / -1 LH&LL / 0
  overlap at the correction low (tol 0.3 ATR(H4)): H4水平線 / 日足水平線 / H4MA(20 or 75) / H4確立TL (multi_tl3, 3rd point) / フィボ38-62
python3 wave.py SYM  ->  SYM_wave.pkl (signals + features + R for P1-3 x X1-3)"""
import sys, numpy as np, pandas as pd
import ctl_entry as CE
from ctl_bt import atr
from hull_tl import multi_tl3
from rvlib import areas, server_to_jst_min
sym = CE.sym; m = CE.m; n = CE.n; T15 = CE.T15
import os
TRG = os.environ.get('TRIG', 'E2')
S = CE.run(); S = S[S.trig == TRG].copy()
S['te'] = pd.DatetimeIndex(T15[S.t.values])
S = S.sort_values('env').drop_duplicates(['s', 't']).assign(env='AB').reset_index(drop=True)   # one row per signal (A or B)
R = CE.sim(S)
agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
H4 = m.resample('4h').agg(agg).dropna(); H4['atr'] = atr(H4).values
D1 = m.resample('1D').agg(agg).dropna(); D1 = D1[D1.index.dayofweek < 5]; D1['atr'] = atr(D1).values
k3 = 3
for X in (H4, D1): X['ma20'] = X.c.rolling(20).mean(); X['ma75'] = X.c.rolling(75).mean()
E = pd.read_pickle(f'{sym}_ctl.pkl').query("tf == 'M15'")
def piv(h, l, k):
    N = len(h); ph = np.zeros(N, bool); pl = np.zeros(N, bool)
    for i in range(k, N - k): ph[i] = h[i] >= h[i - k:i + k + 1].max(); pl[i] = l[i] <= l[i - k:i + k + 1].min()
    return np.where(ph)[0], np.where(pl)[0]
TL = {s: multi_tl3(H4, 60, s) for s in (1, -1)}
rows = []
for s in (1, -1):
    f = (lambda v: v) if s > 0 else (lambda v: -v)
    h4h, h4l = (H4.h.values, H4.l.values) if s > 0 else (-H4.l.values, -H4.h.values)
    d1h, d1l = (D1.h.values, D1.l.values) if s > 0 else (-D1.l.values, -D1.h.values)
    k4 = 2; ih4, il4 = piv(h4h, h4l, k4); av_h4 = H4.index.values[np.minimum(ih4 + k4 + 1, len(H4) - 1)]; av_l4 = H4.index.values[np.minimum(il4 + k4 + 1, len(H4) - 1)]
    kd = 2; ihd, ild = piv(d1h, d1l, kd); av_hd = D1.index.values[np.minimum(ihd + kd + 1, len(D1) - 1)]; av_ld = D1.index.values[np.minimum(ild + kd + 1, len(D1) - 1)]
    Es = E[E.s == s].te.values
    hi, lo, cl, _ = getattr(CE, f'SIDE{s}')
    for r in S[S.s == s].itertuples():
        T = T15[r.t]; en = f(m.c.values[r.t]) + CE.SPREAD[sym]; sl = r.c_lo - 1.0 * CE.A1[r.t]; risk = en - sl
        i4 = np.searchsorted(H4.index.values, T, side='right') - 2          # last closed H4 bar
        a4 = H4.atr.values[i4]
        # wave
        L = il4[av_l4 <= T]
        if len(L) < 3: continue
        last = L[-1]; nwave = 1
        for q in range(len(L) - 1, 0, -1):
            if h4l[L[q]] > h4l[L[q - 1]]: nwave += 1
            else: break
        ext = (en - h4l[last]) / a4
        npb = int(((Es > H4.index.values[last]) & (Es < T)).sum())
        # room to the nearest daily level ahead
        iD = np.searchsorted(D1.index.values, T, side='right') - 2; aD = D1.atr.values[iD]
        okd = (av_hd <= T) & (ihd >= iD - 250); okl = (av_ld <= T) & (ild >= iD - 250)
        lv = np.r_[d1h[ihd[okd]], d1l[ild[okl]]]; ahead = lv[lv > en + 0.1 * a4]
        room = (ahead.min() - en) if len(ahead) else np.nan
        # room v2: only levels that existed before this H4 leg began (not the leg's own high), D1 and H4
        L0t = H4.index.values[last]
        lv2 = np.r_[d1h[ihd[(D1.index.values[ihd] < L0t) & (ihd >= iD - 250)]], d1l[ild[(D1.index.values[ild] < L0t) & (ild >= iD - 250)]]]
        lv4 = np.r_[h4h[ih4[(H4.index.values[ih4] < L0t) & (ih4 >= i4 - 180)]], h4l[il4[(H4.index.values[il4] < L0t) & (il4 >= i4 - 180)]]]
        ah2 = lv2[lv2 > en + 0.1 * a4]; ah4 = lv4[lv4 > en + 0.1 * a4]
        room2 = (ah2.min() - en) if len(ah2) else np.nan; room4 = (ah4.min() - en) if len(ah4) else np.nan
        # daily-level progress: leg start = lowest low since the last D1 close on the other side of D1 SMA20 (max 120 days)
        dcl = D1.c.values if s > 0 else -D1.c.values; dma20 = D1.ma20.values if s > 0 else -D1.ma20.values
        oth = np.where(dcl[max(0, iD - 120):iD + 1] < dma20[max(0, iD - 120):iD + 1])[0]; j0 = max(0, iD - 120) + (oth[-1] if len(oth) else 0)
        jl = j0 + int(np.argmin(d1l[j0:iD + 1])); legT = D1.index.values[jl]
        d_ext = (en - d1l[jl]) / aD; d_days = iD - jl
        sl3 = il4[(H4.index.values[il4] > legT) & (av_l4 <= T)]; d_h4w = len(sl3)
        d_pb = int(((Es > legT) & (Es < T)).sum())
        # daily-level progress (alt): leg start = last confirmed D1 swing low (3 bars each side)
        pl3 = np.array([i for i in range(3, iD - 2) if d1l[i] <= d1l[i - 3:i + 4].min()]) if False else None
        # daily direction
        dma = np.sign(f(D1.ma20.values[iD] - D1.ma75.values[iD]))
        HH = d1h[ihd[av_hd <= T]][-2:]; LL = d1l[ild[av_ld <= T]][-2:]
        ddow = 1 if (len(HH) == 2 and len(LL) == 2 and HH[1] > HH[0] and LL[1] > LL[0]) else -1 if (len(HH) == 2 and len(LL) == 2 and HH[1] < HH[0] and LL[1] < LL[0]) else 0
        # overlap at the correction low
        tol = 0.3 * a4; cl_t = m.index.values[r.a + 1 + int(np.argmin(lo[r.a + 1:r.t + 1]))] if r.t > r.a else m.index.values[r.a]
        j4 = np.searchsorted(H4.index.values, cl_t, side='right') - 1; a_t = m.index.values[r.a]
        old4 = np.r_[h4h[ih4[(av_h4 <= a_t) & (ih4 >= j4 - 120)]], h4l[il4[(av_l4 <= a_t) & (il4 >= j4 - 120)]]]
        oldd = np.r_[d1h[ihd[(av_hd <= a_t) & (ihd >= iD - 250)]], d1l[ild[(av_ld <= a_t) & (ild >= iD - 250)]]]
        o_h4 = bool(np.any(np.abs(old4 - r.c_lo) <= tol)); o_d1 = bool(np.any(np.abs(oldd - r.c_lo) <= tol))
        mas = [f(H4.ma20.values[j4 - 1]), f(H4.ma75.values[j4 - 1])]; o_ma = any(abs(v - r.c_lo) <= tol for v in mas if v == v)
        o_tl = any(abs(f(v) - r.c_lo) <= tol for v, k, o, j in TL[s][j4]) if j4 < len(H4) else False
        imp_lo = lo[max(0, r.a - 96):r.a + 1].min(); dep = (hi[r.a] - r.c_lo) / (hi[r.a] - imp_lo) if hi[r.a] > imp_lo else np.nan
        o_fib = bool(0.38 <= dep <= 0.62)
        rows.append(dict(日足_伸び=d_ext, 日足_日数=d_days, 日足_H4押し=d_h4w, 日足_M15押し=d_pb, s=s, t=r.t, a=r.a, c_lo=r.c_lo, en=en, L0t=pd.Timestamp(L0t), L0=h4l[last], 余地2_R=room2 / risk if room2 == room2 else np.nan, 余地2_H4ATR=room2 / a4 if room2 == room2 else np.nan, 余地H4_R=room4 / risk if room4 == room4 else np.nan, A4=a4, te=pd.Timestamp(T), H4番目=nwave, 伸び_H4ATR=ext, 押し回数=npb, 余地_R=room / risk if room == room else np.nan, 余地_D1ATR=room / aD if room == room else np.nan,
                         日足MA=dma, 日足ダウ=ddow, H4水平線=o_h4, 日足水平線=o_d1, H4MA=o_ma, H4確立TL=o_tl, フィボ=o_fib, 押しの深さ=dep))
F = pd.DataFrame(rows)
A = areas(sym); a0 = min(a['a'] for a in A); b0 = max(a['b'] for a in A)
F['tj'] = server_to_jst_min(pd.DatetimeIndex(F.te)); F['in_win'] = (F.tj >= a0) & (F.tj <= b0)
F['ok'] = [any(a['s'] == s and a['a'] - 2880 <= t <= a['b'] for a in A) for s, t in zip(F.s, F.tj)]
F['late'] = [(not o) and any(a['s'] == s and a['b'] < t <= a['b'] + 7 * 1440 for a in A) for o, s, t in zip(F.ok, F.s, F.tj)]
R = R.pivot_table(index=['te', 's'], columns=['stop', 'exit'], values='R'); R.columns = [a + b for a, b in R.columns]; R = R.reset_index()
F = F.merge(R, on=['te', 's'], how='left'); F['sym'] = sym
F.to_pickle(f'{sym}_wave.pkl' if TRG == 'E2' else f'{sym}_wave_{TRG}.pkl'); print(sym, 'signals', len(F), 'in window', int(F.in_win.sum()), 'ok', int(F[F.in_win].ok.sum()))
