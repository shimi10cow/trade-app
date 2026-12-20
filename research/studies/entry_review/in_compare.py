"""Inside the same areas: live EAs vs A/B (T3 entry).  Where in the area (time / box price), stop size, result.
Then: the same A/B entries replayed with wider stops (k x ATR(H4) from the entry, and below the H4 swing) to test 'the stop is the problem'.
Results also in ATR(H4) units so different stop sizes compare fairly.   python3 in_compare.py"""
import numpy as np, pandas as pd
from rvlib import bars, areas, server_to_jst_min
from ctl_bt import SPREAD, swings, atr
pd.set_option('display.width', 250)
def area_of(A, s, tj):
    for a in A:
        if a['s'] == s and a['a'] - 2880 <= tj <= a['b']: return a
def sim(H, L, C, T15, j, s, en, sl, sw, act=1.0, days=20):
    (lt, lp), (ht, hp) = sw; R = s * (en - sl); best = 0; stop = sl; k = j + 1; end = min(len(C) - 1, j + days * 96)
    while k <= end:
        if (L[k] <= stop) if s > 0 else (H[k] >= stop): return s * (stop - en) / R, k
        best = max(best, s * ((H[k] if s > 0 else L[k]) - en) / R)
        if best >= act:
            if s > 0:
                q = np.searchsorted(lt, T15[k], side='right') - 1
                if q >= 0 and lp[q] < C[k] and lp[q] > stop: stop = lp[q]
            else:
                q = np.searchsorted(ht, T15[k], side='right') - 1
                if q >= 0 and hp[q] > C[k] and hp[q] < stop: stop = hp[q]
        k += 1
    return s * (C[min(k, len(C) - 1)] - en) / R, k
rows = []; rep = []
B3 = pd.read_pickle('ctl_bt3_trades.pkl'); B3 = B3[(B3.timing == 'T3') & (B3.exit == 'X1') & B3.in_win]
for sym in ('EURUSD', 'GBPUSD'):
    m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}; H4 = m.resample('4h').agg(agg).dropna(); H1 = m.resample('1h').agg(agg).dropna()
    a4 = atr(H4); a4.index = a4.index + pd.Timedelta(hours=4); A4 = a4.reindex(m.index + pd.Timedelta(minutes=15), method='ffill').values
    T15 = (m.index + pd.Timedelta(minutes=15)).values; H, L, C = m.h.values, m.l.values, m.c.values
    SWH1 = swings(H1, pd.Timedelta(hours=1)); SWH4 = swings(H4, pd.Timedelta(hours=4)); A = areas(sym)
    def info(src, key, s, tj, j, en, sl, R):
        a = area_of(A, s, tj)
        if a is None: return None
        w = a['hi'] - a['lo']; bp = (en - a['lo']) / w if w > 0 else np.nan; bp = bp if s > 0 else 1 - bp
        return dict(sym=sym, 種類=src, key=key, 時間位置=(tj - a['a']) / max(1, a['b'] - a['a']), 箱の価格位置=bp, 損切りpips=abs(en - sl) * 1e4, 損切り_H4ATR=abs(en - sl) / A4[j],
                    R=R, 結果_H4ATR=R * abs(en - sl) / A4[j], 型=a['typ'])
    X = pd.read_pickle(f'{sym}_compare.pkl'); X = X[(X.src == '本番') & X.pos.str.startswith('1')]
    for r in X.itertuples():
        j = int(np.searchsorted(T15, np.datetime64(pd.Timestamp(r.t) + pd.Timedelta(minutes=15)))) - 1
        d = info('既存EA', r.key, int(r.side), r.tj, max(0, j), r.entry, r.sl, r.R)
        if d: rows.append(d)
    Y = B3[B3.sym == sym]
    for r in Y.itertuples():
        j = int(np.searchsorted(T15, np.datetime64(r.te))); s = r.s; en = C[j] + s * SPREAD[sym]; sl = en - s * r.risk / 1e4
        tj = server_to_jst_min(pd.DatetimeIndex([r.te]))[0]
        d = info('A/B (T3)', r.setup[:1], s, tj, j, en, sl, r.R)
        if d: rows.append(d)
        # replay with wider stops, all A/B trades (in and out of areas)
        for nm, slx in [('今（M15押し安値−0.2ATR）', sl)] + [(f'エントリーから{k}×H4ATR', en - s * k * A4[j]) for k in (0.5, 1.0, 1.5, 2.0)]:
            for xn, sw in (('H1トレール', SWH1), ('H4トレール', SWH4)):
                R_, _ = sim(H, L, C, T15, j, s, en, slx, sw)
                rep.append(dict(sym=sym, setup=r.setup[:1], 損切り=nm, 出口=xn, エリア内=d is not None, R=R_, 結果_H4ATR=R_ * abs(en - slx) / A4[j]))
D = pd.DataFrame(rows)
print('■ エリア内の取引：既存EA と A/B の比較（中央値、R と結果は平均）')
print(D.groupby(['sym', '種類']).agg(回数=('R', 'size'), 時間位置=('時間位置', 'median'), 箱の価格位置=('箱の価格位置', 'median'), 損切りpips=('損切りpips', 'median'),
      損切り_H4ATR=('損切り_H4ATR', 'median'), 勝率=('R', lambda x: (x > 0).mean() * 100), 平均R=('R', 'mean'), 平均結果_H4ATR=('結果_H4ATR', 'mean')).round(2).to_string())
print('\n既存EA（エリア内）のEA別'); print(D[D.種類 == '既存EA'].groupby(['sym', 'key']).agg(回数=('R', 'size'), 損切り_H4ATR=('損切り_H4ATR', 'median'), 時間位置=('時間位置', 'median'), 平均R=('R', 'mean'), 平均結果_H4ATR=('結果_H4ATR', 'mean')).round(2).to_string())
P = pd.DataFrame(rep)
print('\n■ A/B の同じエントリーを、損切りを広げて再計算（平均R / 平均結果[H4ATR単位]）')
g = P.groupby(['sym', '損切り', '出口', 'エリア内']).agg(回数=('R', 'size'), 勝率=('R', lambda x: (x > 0).mean() * 100), 平均R=('R', 'mean'), 平均_H4ATR=('結果_H4ATR', 'mean')).round(2)
print(g.unstack('エリア内').to_string())
print('\n全体（エリア内＋外）'); print(P.groupby(['sym', '損切り', '出口']).agg(回数=('R', 'size'), 平均R=('R', 'mean'), 合計_H4ATR=('結果_H4ATR', 'sum')).round(2).to_string())
D.to_pickle('in_compare.pkl'); P.to_pickle('in_compare_replay.pkl')
