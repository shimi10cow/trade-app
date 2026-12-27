"""A / B round 3: entry timing after the qualifying correction-TL break (setup = A or B at the break, valid 24h).
T1 = the break bar close (round 1)   T2 = first M15 stochastic (14,3,3) K>D cross from below 20 (sell: above 80) after the break
T3 = after the break, an M15 pullback swing low (k=2, confirmed) then a close above the M15 swing high before it (2nd leg start)
Stop: below the lowest low from the correction start to the entry -0.2 ATR(H1) (T1: the correction low).  Exits X1 (H1 trail from +1R) / X3 (H4 trail from +1R).
One position per side; a setup is used once.   python3 ctl_bt3.py"""
import numpy as np, pandas as pd
from rvlib import bars
from ctl_bt import SETUPS, SPREAD, swings, atr
def run(sym):
    m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
    H1 = m.resample('1h').agg(agg).dropna(); H4 = m.resample('4h').agg(agg).dropna()
    a1 = atr(H1); a1.index = a1.index + pd.Timedelta(hours=1); A1 = a1.reindex(m.index + pd.Timedelta(minutes=15), method='ffill').values
    SW = {'X1': swings(H1, pd.Timedelta(hours=1)), 'X3': swings(H4, pd.Timedelta(hours=4))}
    T15 = (m.index + pd.Timedelta(minutes=15)).values; H, L, C = m.h.values, m.l.values, m.c.values; n = len(C)
    lo14 = pd.Series(L).rolling(14).min(); hi14 = pd.Series(H).rolling(14).max(); K = (100 * (pd.Series(C) - lo14) / (hi14 - lo14)).rolling(3).mean(); D = K.rolling(3).mean()
    K, D = K.values, D.values
    k2 = 2; ph = np.zeros(n, bool); pl = np.zeros(n, bool)
    for i in range(k2, n - k2): ph[i] = H[i] >= H[i - k2:i + k2 + 1].max(); pl[i] = L[i] <= L[i - k2:i + k2 + 1].min()
    E = pd.read_pickle(f'{sym}_ctl.pkl'); E = E[E.tf == 'M15'].sort_values('te').reset_index(drop=True)
    out = []
    for sn, f in SETUPS.items():
        S = E[f(E)]
        for tn in ('T1', 'T2', 'T3'):
            for xn in ('X1', 'X3'):
                (lt, lp), (ht, hp) = SW[xn]; busy = {1: np.datetime64('1970-01-01'), -1: np.datetime64('1970-01-01')}; last = {1: -1e18, -1: -1e18}
                for r in S.itertuples():
                    s = r.s; j0 = int(np.searchsorted(T15, np.datetime64(r.te)))
                    if j0 >= n - 2 or T15[j0] != np.datetime64(r.te) or r.tj - last[s] < 720: continue
                    ext = r.low if s > 0 else -r.low; jend = min(n - 2, j0 + 96); j = None
                    if tn == 'T1': j = j0
                    elif tn == 'T2':
                        for q in range(j0 + 1, jend):
                            if (s > 0 and K[q - 1] < 20 and K[q] > D[q] and K[q - 1] <= D[q - 1]) or (s < 0 and K[q - 1] > 80 and K[q] < D[q] and K[q - 1] >= D[q - 1]): j = q; break
                    else:
                        pb = None
                        for q in range(j0 + 1, jend):
                            c_ = q - k2                                         # pivot confirmed at q
                            if c_ > j0 and pb is None and ((pl[c_] if s > 0 else ph[c_])):
                                prev = [x for x in range(j0 - 20, c_) if (ph[x] if s > 0 else pl[x])]
                                if prev: pb = (c_, (H if s > 0 else L)[prev[-1]])
                            if pb is not None and s * (C[q] - pb[1]) > 0: j = q; break
                    if j is None: last[s] = r.tj; continue
                    if np.datetime64(T15[j]) < busy[s]: continue
                    en = C[j] + s * SPREAD[sym]
                    ext2 = min(ext, L[j0:j + 1].min()) if s > 0 else max(ext, H[j0:j + 1].max())
                    sl = ext2 - s * 0.2 * A1[j]; R = s * (en - sl)
                    if not R > 0: continue
                    best = 0.0; stop = sl; ex = None; k = j + 1; end = min(n - 1, j + 20 * 96)
                    while k <= end:
                        if (L[k] <= stop) if s > 0 else (H[k] >= stop): ex = stop; break
                        best = max(best, s * ((H[k] if s > 0 else L[k]) - en) / R)
                        if best >= 1.0:
                            if s > 0:
                                q = np.searchsorted(lt, T15[k], side='right') - 1
                                if q >= 0 and lp[q] < C[k] and lp[q] > stop: stop = lp[q]
                            else:
                                q = np.searchsorted(ht, T15[k], side='right') - 1
                                if q >= 0 and hp[q] > C[k] and hp[q] < stop: stop = hp[q]
                        k += 1
                    if ex is None: ex = C[min(k, n - 1)]
                    busy[s] = T15[min(k, n - 1)]; last[s] = r.tj
                    out.append(dict(sym=sym, setup=sn, timing=tn, exit=xn, s=s, aid=r.aid, te=pd.Timestamp(T15[j]), R=s * (ex - en) / R, risk=R * 1e4, ok=r.ok, in_win=r.in_win,
                                    wait_h=(j - j0) / 4))
    return out
if __name__ == '__main__':
    Tr = pd.DataFrame(run('EURUSD') + run('GBPUSD')); Tr.to_pickle('ctl_bt3_trades.pkl')
    Tr['期'] = np.where(Tr.te < '2021-12-01', 'a', np.where(Tr.te < '2024-07-01', 'b', 'c'))
    def summ(X):
        eq = X.sort_values('te').R.cumsum(); w = X.R[X.R > 0].sum(); l_ = -X.R[X.R < 0].sum(); W = X[X.in_win]
        return pd.Series(dict(回数_年=round(len(X) / 7.5, 1), 勝率=round((X.R > 0).mean() * 100), 平均R=round(X.R.mean(), 2), 合計R=round(X.R.sum(), 1), PF=round(w / l_, 2) if l_ else np.nan,
                              最大DD=round((eq.cummax() - eq).max(), 1), 未使用19_21=round(X.R[X['期'] == 'a'].sum(), 1), 前半21_24=round(X.R[X['期'] == 'b'].sum(), 1), 後半24_26=round(X.R[X['期'] == 'c'].sum(), 1),
                              エリア内平均R=round(W.R[W.ok].mean(), 2), エリア外平均R=round(W.R[~W.ok].mean(), 2), 損切りpips=round(X.risk.median(), 1), 待ち時間h=round(X.wait_h.median(), 1)))
    pd.set_option('display.width', 300); pd.set_option('display.max_rows', 200)
    print(Tr.groupby(['sym', 'setup', 'timing', 'exit']).apply(summ).to_string())
