"""Candidate table v2: EURUSD_cand.pkl + daily-regime features + area labels for two windows (new 2021-12..2026-12, old 2016-01..2017-12).
D1_ADX = ADX(14) of D1;  D1_幅60 = 60-day high-low / ATR(D1) (small = range);  D1_傾き = SMA20 change over 10 days / ATR(D1), side-adjusted;
D1_位置60 = where the close sits in the 60-day range (side-adjusted, 1 = at the top for buys).   Run in long20.  python3 cand2.py"""
import sys; sys.path.insert(0, '.')
import numpy as np, pandas as pd
from rvlib import bars, areas, server_to_jst_min
E = pd.read_pickle('EURUSD_cand.pkl')
m = bars('EURUSD'); D = m.resample('1D').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna(); D = D[D.index.dayofweek < 5]
h, l, c = D.h, D.l, D.c; tr = np.maximum(h - l, np.maximum(abs(h - c.shift()), abs(l - c.shift()))); atr = tr.rolling(14).mean()
up = h.diff(); dn = -l.diff(); pdm = np.where((up > dn) & (up > 0), up, 0); ndm = np.where((dn > up) & (dn > 0), dn, 0)
a = 1 / 14; trs = tr.ewm(alpha=a).mean(); pdi = 100 * pd.Series(pdm, D.index).ewm(alpha=a).mean() / trs; ndi = 100 * pd.Series(ndm, D.index).ewm(alpha=a).mean() / trs
adx = (100 * abs(pdi - ndi) / (pdi + ndi)).ewm(alpha=a).mean()
ma = c.rolling(20).mean(); hh = h.rolling(60).max(); ll = l.rolling(60).min()
F = pd.DataFrame({'adx': adx, 'w60': (hh - ll) / atr, 'slope': (ma - ma.shift(10)) / atr, 'pos': (c - ll) / (hh - ll), 'dip': pdi - ndi})
F.index = F.index + pd.Timedelta(days=1)                                  # known after the D1 close
j = np.searchsorted(F.index.values, E.te.values, side='right') - 1; X = F.values[np.clip(j, 0, None)]
s = E.s.values
E['D1_ADX'] = X[:, 0]; E['D1_幅60'] = X[:, 1]; E['D1_傾き'] = s * X[:, 2]; E['D1_位置60'] = np.where(s > 0, X[:, 3], 1 - X[:, 3]); E['D1_DI差'] = s * X[:, 4]
AR = areas('EURUSD'); tj = E.tj.values
def lab(w0, w1):
    A = [x for x in AR if w0 <= x['a'] <= w1]
    win = (tj >= w0) & (tj <= w1)
    ok = np.array([any(x['s'] == ss and x['a'] - 2880 <= t <= x['b'] for x in A) for t, ss in zip(tj, s)])
    return win, ok, len(A)
J = lambda d: int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp(d)]))[0])
E['win_new'], E['ok_new'], nn = lab(J('2021-12-01'), J('2026-12-31'))
E['win_old'], E['ok_old'], no = lab(J('2016-01-01'), J('2017-12-31'))
E.to_pickle('EURUSD_cand2.pkl'); print('areas new', nn, 'old', no, '| base precision new', round(E[E.win_new].ok_new.mean() * 100), 'old', round(E[E.win_old].ok_old.mean() * 100))
