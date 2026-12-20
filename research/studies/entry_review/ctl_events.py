"""Timing fixed = correction-TL break (H1 and M15). For every break: the environment that led to it, and whether it was inside the user's area.
Correction TL (buy; sell mirrored): A = the highest confirmed pivot high of the last N bars; the line from A tangent to the later confirmed pivot highs
(outer tangent, falling); the correction must have gone >= 1 ATR (that TF) below A; break = first close above the line. One break per line.
Output: SYM_ctl.pkl (events with features and labels) + check: do the areas start at such a break?   python3 ctl_events.py SYM"""
import sys, os, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import tl_avoid as V                       # sig_grid frames, type_rules masks (TR.B), TL-break avoidance (V.AV)
from sig_grid import H1, H4, D1, h4, d1, c, sym
import tl3_check as K                      # established auto TL touches (K.M3)
TR = V.TR; tj = TR.tj; A_ = TR.A; n = len(c)
from rvlib import bars, server_to_jst_min
def atr(X):
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); return tr.rolling(14).mean().values
def ctl(X, s, N, k=2, depth=1.0):
    hi = X.h.values if s > 0 else -X.l.values; lo = X.l.values if s > 0 else -X.h.values; cl = X.c.values if s > 0 else -X.c.values
    at = atr(X); m = len(X)
    piv = np.zeros(m, bool)
    for i in range(k, m - k): piv[i] = hi[i] >= hi[i - k:i + k + 1].max()
    ev = []; used = set()
    for t in range(N, m):
        lim = t - k - 1                                            # pivots confirmed by bar t-1
        w = np.arange(t - N, lim + 1); pw = w[piv[w]]
        if len(pw) < 2: continue
        a = pw[np.argmax(hi[pw])]
        if a in used: continue
        later = pw[pw > a]
        if not len(later): continue
        sl = (hi[later] - hi[a]) / (later - a); j = later[np.argmax(sl)]; kk = sl.max()
        if kk >= 0: continue
        if lo[a:t].min() > hi[a] - depth * at[t - 1]: continue     # not a real correction
        line = lambda x: hi[a] + kk * (x - a)
        seg = np.arange(j + 1, t)
        if len(seg) and np.any(cl[seg] > line(seg)): used.add(a); continue   # already broken earlier (missed) -> drop this line
        if cl[t] > line(t):
            used.add(a); low_i = a + int(np.argmin(lo[a:t + 1]))
            imp_lo = lo[max(0, a - N):a + 1].min()
            ev.append(dict(t=X.index[t], a_t=X.index[a], low_t=X.index[low_i], A=hi[a], low=lo[low_i], imp_lo=imp_lo, n_corr=t - a))
    return ev
m15 = bars(sym)
out = []
for tf, X, N, close_add in (('H1', H1, 40, pd.Timedelta(hours=1)), ('M15', m15, 96, pd.Timedelta(minutes=15))):
    for s in (1, -1):
        for e in ctl(X, s, N):
            te = e['t'] + close_add                                  # bar close time (server)
            i = int(np.searchsorted(H1.index.values + np.timedelta64(1, 'h'), te.to_datetime64(), side='right')) - 1   # last CLOSED H1 bar at te
            if i < 80 or i >= n - 1: continue
            out.append(dict(tf=tf, s=s, te=te, i=i, **{k: e[k] for k in ('a_t', 'low_t', 'A', 'low', 'imp_lo', 'n_corr')}))
E = pd.DataFrame(out); E['tj'] = server_to_jst_min(pd.DatetimeIndex(E.te))
E["in_win"] = (E.tj >= tj[TR.win].min()) & (E.tj <= tj[TR.win].max()); E = E.reset_index(drop=True)
# labels
def lab(r):
    for a in A_:
        if a['s'] == r.s and a['a'] <= r.tj <= a['b']: return '中', a['typ'], a['id']
    for a in A_:
        if a['s'] == r.s and a['a'] - 2880 <= r.tj < a['a']: return '直前', a['typ'], a['id']
    if any(a['s'] != r.s and a['a'] <= r.tj <= a['b'] for a in A_): return '逆', '', ''
    return '外', '', ''
E[['L', 'typ', 'aid']] = pd.DataFrame([lab(r) for r in E.itertuples()], index=E.index)
E['ok'] = E.L.isin(['中', '直前'])
# ---------- environment features (closed bars at the H1 bar i) ----------
H1atr = atr(H1); H1ma20 = H1.c.rolling(20).mean().values; H1ma75 = H1.c.rolling(75).mean().values
g4 = h4.atr.values; gD = d1.atr.values
r4hi = H4.h.rolling(60).max(); r4lo = H4.l.rolling(60).min(); rng = ((H4.c - r4lo) / (r4hi - r4lo)); rng.index = rng.index + pd.Timedelta(hours=4)
rngH1 = rng.reindex(H1.index + pd.Timedelta(hours=1), method='ffill').values
H1t = H1.index.values
F = []
for r in E.itertuples():
    i, s = r.i, r.s
    w0 = int(np.searchsorted(H1t, np.datetime64(r.a_t), side='left')); w = slice(max(0, w0), i + 1)       # correction window in H1 bars
    imp = (r.A - r.imp_lo) * 1.0; dep = (r.A - r.low) / imp if imp > 0 else np.nan
    sgn_low = r.low if s > 0 else -r.low                                                           # real price of the correction extreme
    F.append(dict(
        日足MA差=s * (d1.ma20.values[i] - d1.ma75.values[i]) / gD[i], 日足MA20との位置=s * (c[i] - d1.ma20.values[i]) / gD[i], 日足ダウ=s * d1.dow.values[i],
        H4MA差=s * (h4.ma20.values[i] - h4.ma75.values[i]) / g4[i], H4MA20との位置=s * (c[i] - h4.ma20.values[i]) / g4[i], H4MA75との位置=s * (c[i] - h4.ma75.values[i]) / g4[i],
        H4ダウ=s * h4.dow.values[i], H1MA差=s * (H1ma20[i] - H1ma75[i]) / H1atr[i], H1MA75との位置=s * (c[i] - H1ma75[i]) / H1atr[i], H1ダウ=s * H1.dow.values[i],
        推進の大きさ_H4ATR=imp / g4[i], 押しの深さ=dep, 押しの長さ_時間=(r.te - r.a_t).total_seconds() / 3600,
        押しがH4MA20に届いた=float(s * (sgn_low - h4.ma20.values[i]) <= 0.2 * g4[i]), 押しがH4MA75に届いた=float(s * (sgn_low - h4.ma75.values[i]) <= 0.2 * g4[i]),
        押しで推進TLタッチ=float((K.M3[s]['h4tl'][w] | K.M3[s]['d1tl'][w]).any()), 押しでH4水平線タッチ=float((TR.B[s]['rr'][w] | TR.B[s]['sr'][w]).any()),
        TL割れ後=float(V.AV[s]['H4'][i] | V.AV[s]['D1'][i]), H4ストキャス=(h4.K.values[i] if s > 0 else 100 - h4.K.values[i]),
        H4レンジ内位置=(rngH1[i] if s > 0 else 1 - rngH1[i])))
E = pd.concat([E, pd.DataFrame(F, index=E.index)], axis=1)
E['sym'] = sym; E.to_pickle(f'{sym}_ctl.pkl')
# ---------- check: do the areas start at a correction-TL break? ----------
yrs = (tj[TR.win].max() - tj[TR.win].min()) / 525600; E = E[E.in_win]
print(f'{sym}: 調整TLブレイク  H1 {int((E.tf == "H1").sum() / yrs)}回/年  M15 {int((E.tf == "M15").sum() / yrs)}回/年')
for tf in ('H1', 'M15', 'どちらか'):
    X = E if tf == 'どちらか' else E[E.tf == tf]
    st = [bool(((X.s == a['s']) & (X.tj >= a['a'] - 720) & (X.tj <= a['a'] + 1440)).any()) for a in A_]
    inn = [bool(((X.s == a['s']) & (X.tj >= a['a'] - 2880) & (X.tj <= a['b'])).any()) for a in A_]
    print(f'  {tf:5s}: エリア開始の前12h〜後24hにブレイクあり {sum(st)}/{len(A_)}   エリア内(直前含む)のどこかにあり {sum(inn)}/{len(A_)}   精度(全ブレイク) {X.ok.mean() * 100:.0f}%')
