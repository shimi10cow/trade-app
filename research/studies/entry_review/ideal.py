"""Step 1-2: automatic 'ideal entries' from price alone (no entry rule), 20 years, and how well they match the user's areas (2021-12 .. 2026-12).
At every H1 close, side s: good if price runs +f ATR(H4) before it goes -a ATR(H4) against (max 20 days).  Consecutive good H1 bars of one side (gaps <= 12h) = one zone.
Match: recall = share of areas with a good bar inside [area start - 48h, area end]; precision = share of zones (2021-12..) that touch an area (same side, same window).
Run in long20.  python3 ideal.py EURUSD"""
import sys; sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
from rvlib import bars, areas, server_to_jst_min
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
H1 = m.resample('1h').agg(agg).dropna(); H4 = m.resample('4h').agg(agg).dropna()
def atr(X): tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); return tr.rolling(14).mean()
a4 = atr(H4); a4.index = a4.index + pd.Timedelta(hours=4); A4 = a4.reindex(H1.index + pd.Timedelta(hours=1), method='ffill').values   # last closed H4 ATR at H1 close
h, l, c = H1.h.values, H1.l.values, H1.c.values; n = len(c); TJ = server_to_jst_min(pd.DatetimeIndex(H1.index + pd.Timedelta(hours=1)))
def label(s, a, f, H=480):
    hi, lo, cl = (h, l, c) if s > 0 else (-l, -h, -c); out = np.zeros(n, bool)
    for t in range(n - 1):
        if not A4[t] > 0: continue
        up = cl[t] + f * A4[t]; dn = cl[t] - a * A4[t]; e = min(n, t + 1 + H)
        hit_dn = np.flatnonzero(lo[t + 1:e] <= dn); hit_up = np.flatnonzero(hi[t + 1:e] >= up)
        if len(hit_up) and (not len(hit_dn) or hit_up[0] < hit_dn[0]): out[t] = True
    return out
GAP = 12
def zones(g, s):
    idx = np.flatnonzero(g); Z = []
    for i in idx:
        if Z and i - Z[-1][1] <= GAP: Z[-1][1] = i
        else: Z.append([i, i])
    return [dict(s=s, a=int(TJ[x]), b=int(TJ[y]), i=x, j=y) for x, y in Z]
if __name__ == '__main__':
    AR = areas(sym); w0 = min(x['a'] for x in AR) - 2880; w1 = max(x['b'] for x in AR)
    rows = []; keep = {}
    for a in (0.5, 0.75, 1.0):
        for f in (6, 8, 10, 12):
            G = {s: label(s, a, f) for s in (1, -1)}
            Z = zones(G[1], 1) + zones(G[-1], -1)
            Zw = [z for z in Z if w0 <= z['a'] <= w1]
            inwin = (TJ >= w0) & (TJ <= w1)
            rec = np.mean([any(G[x['s']][(TJ >= x['a'] - 2880) & (TJ <= x['b'])]) for x in AR])
            prec = np.mean([any(x['s'] == z['s'] and z['a'] <= x['b'] and z['b'] >= x['a'] - 2880 for x in AR) for z in Zw])
            yrs = (H1.index[-1] - H1.index[0]).days / 365.25; yw = (w1 - w0) / 525960
            Zy = pd.Series([pd.Timestamp(H1.index[z['i']]).year for z in Z]).value_counts().sort_index()
            rows.append(dict(逆行=a, 伸び=f, 良いH1足の割合=round((G[1] | G[-1]).mean() * 100, 1), ゾーン_年=round(len(Z) / yrs, 1), 期間内ゾーン_年=round(len(Zw) / yw, 1),
                             エリア再現率=round(rec * 100), ゾーン的中率=round(prec * 100), 年最少=int(Zy.min()), 年最多=int(Zy.max())))
            keep[(a, f)] = (G, Z)
    print('エリア', len(AR), '本（年', round(len(AR) / ((w1 - w0) / 525960), 1), '）')
    print(pd.DataFrame(rows).to_string(index=False))
    pd.to_pickle(dict(keep=keep, TJ=TJ, idx=H1.index, A4=A4), f'{sym}_ideal.pkl')
