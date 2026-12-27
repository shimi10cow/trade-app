"""v3 exit variants (minimum R before the H1 switch) and detailed stats.  python3 v3stats.py EURUSD"""
import sys, io, contextlib; sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()):
    import newea_v3 as V
import numpy as np, pandas as pd
WS = V.WS; n = V.n; H4 = V.H4; iH4 = V.iH4; T15 = V.T15
def sim(r, ext=4, minR=0):
    hi, lo, cl, sw = WS.SD[r.s][0], WS.SD[r.s][1], WS.SD[r.s][2], WS.SD[r.s][9]
    sn = 'H4a' if r.日足_H4押し <= 1 else 'P2'; sl = WS.stop(r, r.t, r.en, r.c_lo, sn); R = r.en - sl
    ma = H4.ma20.values if r.s > 0 else -H4.ma20.values; at4 = H4.atr.values
    best = 0; st = sl; k = r.t + 1; end = min(n - 1, r.t + 20 * 96); ex = None; swk = None
    while k <= end:
        if lo[k] <= st: ex = st; break
        best = max(best, (hi[k] - r.en) / R)
        if swk is None and iH4[k] >= 0 and cl[k] - ma[iH4[k]] > ext * at4[iH4[k]] and best >= minR: swk = k
        if best >= 1.0:
            lt, lp = sw['X1' if swk is not None else 'X3']; q = np.searchsorted(lt, T15[k], side='right') - 1
            if q >= 0 and lp[q] < cl[k] and lp[q] > st: st = lp[q]
        k += 1
    if ex is None: ex = cl[min(k, n - 1)]
    return dict(R=(ex - r.en) / R, tx=pd.Timestamp(T15[min(k, n - 1)]), pips=R / CEpip, sw=swk is not None)
CEpip = 0.0001
X = V.X
def trades(**kw):
    return pd.DataFrame([dict(te=pd.Timestamp(r.te), s=r.s, ok=r.ok, in_win=r.in_win, **sim(r, **kw)) for r in X.itertuples()]).sort_values('te').reset_index(drop=True)
def summ(T, yrs=7.5):
    R = T.R.values; eq = R.cumsum(); pk = np.maximum.accumulate(np.r_[0, eq])[1:]; dd = pk - eq
    # DD length in days (from peak to recovery)
    i_pk = None; longest = 0; last_peak_t = T.te[0]
    for t, e, p in zip(T.te, eq, pk):
        if e >= p: longest = max(longest, (t - last_peak_t).days); last_peak_t = t
    longest = max(longest, (T.te.iloc[-1] - last_peak_t).days)
    st = 0; mx = 0
    for v in R: st = st + 1 if v <= 0 else 0; mx = max(mx, st)
    W, L = R[R > 0], R[R <= 0]
    mo = T.set_index('te').R.resample('ME').sum(); mo = mo[(mo.index >= T.te.min()) & (mo.index <= '2026-12-31')]
    yr = T.set_index('te').R.resample('YE').sum()
    # concurrent positions
    ev = sorted([(a, 1) for a in T.te] + [(b, -1) for b in T.tx]); c = 0; cm = 0
    for _, d in ev: c += d; cm = max(cm, c)
    return {'回数/年': round(len(R) / yrs, 1), '勝率%': round((R > 0).mean() * 100), '平均R': round(R.mean(), 2), '合計R': round(R.sum(), 1),
            '平均勝ちR': round(W.mean(), 2), '平均負けR': round(L.mean(), 2), 'PF': round(W.sum() / -L.sum(), 2), '最大勝ちR': round(R.max(), 1),
            '最大DD_R': round(dd.max(), 1), 'DD最長日数': longest, '最大連敗': mx, '同時保有最大': cm,
            '月勝率%': round((mo > 0).mean() * 100), '最悪月R': round(mo.min(), 1), '最良月R': round(mo.max(), 1), 'マイナス年': int((yr < 0).sum()),
            '平均保有日': round(((T.tx - T.te).dt.total_seconds() / 86400).mean(), 1), 'H1切替%': round(T.sw.mean() * 100), '損切り平均pips': round(T.pips.mean(), 1)}
if __name__ == '__main__':
    pd.set_option('display.width', 250)
    V_ = {'v2(H4のまま)': dict(ext=999), 'v3(4ATRで切替)': dict(ext=4), 'v3+3R以上で切替': dict(ext=4, minR=3), 'v3+4R以上で切替': dict(ext=4, minR=4),
          'v3+5R以上で切替': dict(ext=4, minR=5), '4.5ATR+3R': dict(ext=4.5, minR=3), '3.5ATR+4R': dict(ext=3.5, minR=4)}
    TT = {k: trades(**v) for k, v in V_.items()}
    print(pd.DataFrame({k: summ(T) for k, T in TT.items()}).to_string())
    for k in ('v3(4ATRで切替)', 'v3+4R以上で切替'):
        T = TT[k]; T['年'] = T.te.dt.year
        g = T.groupby('年').R; eq = T.R.cumsum(); T['dd'] = np.maximum.accumulate(eq) - eq
        print('\n■', k); print(pd.DataFrame({'回数': g.size(), '勝率%': g.apply(lambda v: round((v > 0).mean() * 100)), '平均R': g.mean().round(2), '合計R': g.sum().round(1),
                                             '年内最大DD': T.groupby('年').R.apply(lambda v: round((np.maximum.accumulate(np.r_[0, v.cumsum()])[1:] - v.cumsum()).max(), 1))}).to_string())
        TT[k].to_pickle(f'EURUSD_{k}.pkl')
