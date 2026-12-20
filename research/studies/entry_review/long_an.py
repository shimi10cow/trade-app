"""EURUSD research EA v3.1 on the long history (2003-2026) + why some years have few trades.
Run inside scratchpad/long20 (data = Forex Tester M15 2003-2019 shifted to server time + current data).  python3 long_an.py EURUSD"""
import sys, io, contextlib; sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import redo3 as R3
WS = R3.WS; CE = WS.CE; n = CE.n; T15 = CE.T15; H4 = R3.H4; iH4 = R3.iH4; F = R3.F
def sim(r, ext=4, minR=4):
    hi, lo, cl, sw = WS.SD[r.s][0], WS.SD[r.s][1], WS.SD[r.s][2], WS.SD[r.s][9]
    sn = 'H4a' if r.日足_H4押し <= 1 else 'P2'; sl = WS.stop(r, r.t, r.en, r.c_lo, sn); R = r.en - sl
    ma = H4.ma20.values if r.s > 0 else -H4.ma20.values; at4 = H4.atr.values
    best = 0; st = sl; k = r.t + 1; end = min(n - 1, r.t + 20 * 96); ex = None; swk = None
    while k <= end:
        if lo[k] <= st: ex = st; break
        best = max(best, (hi[k] - r.en) / R)
        if swk is None and best >= minR and iH4[k] >= 0 and cl[k] - ma[iH4[k]] > ext * at4[iH4[k]]: swk = k
        if best >= 1.0:
            lt, lp = sw['X1' if swk is not None else 'X3']; q = np.searchsorted(lt, T15[k], side='right') - 1
            if q >= 0 and lp[q] < cl[k] and lp[q] > st: st = lp[q]
        k += 1
    if ex is None: ex = cl[min(k, n - 1)]
    return (ex - r.en) / R, pd.Timestamp(T15[min(k, n - 1)]), R * 1e4
def stats(T, yrs):
    R = T.R.values; eq = R.cumsum(); dd = np.maximum.accumulate(np.r_[0, eq])[1:] - eq
    stk = mx = 0
    for v in R: stk = stk + 1 if v <= 0 else 0; mx = max(mx, stk)
    W, L = R[R > 0], R[R <= 0]; yr = T.groupby(T.te.dt.year).R.sum()
    return {'回数/年': round(len(R) / yrs, 1), '勝率%': round((R > 0).mean() * 100), '平均R': round(R.mean(), 2), '合計R': round(R.sum(), 1), 'PF': round(W.sum() / -L.sum(), 2),
            '最大DD_R': round(dd.max(), 1), '最大連敗': mx, 'マイナス年': f'{int((yr < 0).sum())}/{len(yr)}', '損切りpips': round(T.pips.mean(), 1)}
if __name__ == '__main__':
    pd.set_option('display.width', 250)
    V31 = (F.日足_伸び <= 4) & (F.重なり >= 2) & (F.押し回数 <= 2)
    X = F[V31].sort_values('t')
    T = pd.DataFrame([dict(te=pd.Timestamp(r.te), s=r.s, **dict(zip(('R', 'tx', 'pips'), sim(r)))) for r in X.itertuples()])
    T2 = pd.DataFrame([dict(te=pd.Timestamp(r.te), s=r.s, **dict(zip(('R', 'tx', 'pips'), sim(r, ext=999)))) for r in X.itertuples()])
    T.to_pickle('EURUSD_long_v31.pkl')
    y0 = F.te.min(); yrs = (pd.Timestamp('2026-12-18') - y0).days / 365.25
    print('期間', y0, '〜', '年数', round(yrs, 1))
    S = {'v3.1 全期間': stats(T, yrs), 'v2決済(H4のまま) 全期間': stats(T2, yrs)}
    for a, b in (('2003', '2008'), ('2008', '2013'), ('2013', '2019-06-03'), ('2019-06-03', '2027')):
        Q = T[(T.te >= a) & (T.te < b)]; S[f'v3.1 {a[:4]}〜{b[:4]}'] = stats(Q, ((min(pd.Timestamp(b), pd.Timestamp('2026-12-18')) - max(pd.Timestamp(a), y0)).days) / 365.25)
    print(pd.DataFrame(S).to_string())
    # per year + funnel + market context
    D1 = CE.m.resample('1D').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna(); D1 = D1[D1.index.dayofweek < 5]
    D1['atr'] = CE.atr(D1); D1['ma20'] = D1.c.rolling(20).mean(); D1['ma75'] = D1.c.rolling(75).mean()
    D1['gap'] = (D1.ma20 - D1.ma75).abs() / D1.atr
    yr = lambda s: pd.DatetimeIndex(s).year
    G = pd.DataFrame({'シグナル': F.groupby(yr(F.te)).size(),
                      '①日足伸び≤4': F[F.日足_伸び <= 4].groupby(yr(F[F.日足_伸び <= 4].te)).size(),
                      '②+重なり≥2': F[(F.日足_伸び <= 4) & (F.重なり >= 2)].groupby(yr(F[(F.日足_伸び <= 4) & (F.重なり >= 2)].te)).size(),
                      '③+押し≤2=回数': X.groupby(yr(X.te)).size()}).fillna(0).astype(int)
    G['勝率%'] = T.groupby(T.te.dt.year).R.apply(lambda v: round((v > 0).mean() * 100)); G['合計R'] = T.groupby(T.te.dt.year).R.sum().round(1)
    G['日足ATRpips'] = (D1.atr.groupby(D1.index.year).mean() * 1e4).round(0)
    G['年間値幅_ATR'] = ((D1.h.groupby(D1.index.year).max() - D1.l.groupby(D1.index.year).min()) / D1.atr.groupby(D1.index.year).mean()).round(0)
    G['トレンド日%'] = (D1.gap.groupby(D1.index.year).apply(lambda v: (v > 1.5).mean() * 100)).round(0)
    G['日足伸び>4の%'] = (F.groupby(yr(F.te)).日足_伸び.apply(lambda v: (v > 4).mean() * 100)).round(0)
    G['重なり<2の%'] = F[F.日足_伸び <= 4].groupby(yr(F[F.日足_伸び <= 4].te)).重なり.apply(lambda v: (v < 2).mean() * 100).round(0)
    print(G.fillna('').to_string())
    G.to_pickle('EURUSD_long_years.pkl')
    print('\ncorr(回数, トレンド日%)', round(G['③+押し≤2=回数'].corr(G['トレンド日%']), 2), ' corr(回数, シグナル)', round(G['③+押し≤2=回数'].corr(G['シグナル']), 2),
          ' corr(回数, 日足ATR)', round(G['③+押し≤2=回数'].corr(G['日足ATRpips'].astype(float)), 2), ' corr(回数, 年間値幅)', round(G['③+押し≤2=回数'].corr(G['年間値幅_ATR'].astype(float)), 2))
