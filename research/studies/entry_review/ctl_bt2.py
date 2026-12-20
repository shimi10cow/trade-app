"""A / B round 2: re-entry after a stop + structure-based stops and exits.
Stops : S1 = correction extreme -/+ 0.2 ATR(H1)   S2 = correction extreme -/+ 1.0 ATR(H1)   S3 = last confirmed H4 swing low (high) beyond the entry -/+ 0.2 ATR(H1)
Exits : X1 = H1 swing trail from +1R   X3 = H4 swing trail from +1R   X4 = no trailing until price is beyond the impulse extreme (the correction's start), then H4 swing trail
Re-entry: 'なし' = one position per side and signals 12h apart (round 1);  'あり' = any qualifying break while flat on that side (no 12h gap).
python3 ctl_bt2.py"""
import numpy as np, pandas as pd
from rvlib import bars
from ctl_bt import SETUPS, SPREAD, swings, atr
def run(sym):
    m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
    H1 = m.resample('1h').agg(agg).dropna(); H4 = m.resample('4h').agg(agg).dropna()
    a1 = atr(H1); a1.index = a1.index + pd.Timedelta(hours=1); A1 = a1.reindex(m.index + pd.Timedelta(minutes=15), method='ffill').values
    SW = {'H1': swings(H1, pd.Timedelta(hours=1)), 'H4': swings(H4, pd.Timedelta(hours=4))}
    T15 = (m.index + pd.Timedelta(minutes=15)).values; H, L, C = m.h.values, m.l.values, m.c.values
    E = pd.read_pickle(f'{sym}_ctl.pkl'); E = E[E.tf == 'M15'].sort_values('te').reset_index(drop=True)
    def last_swing(tf, s, t, below):           # most recent confirmed swing low (s>0) below `below` / high above it, known at t
        (lt, lp), (ht, hp) = SW[tf]; ts, ps = (lt, lp) if s > 0 else (ht, hp)
        q = np.searchsorted(ts, t, side='right') - 1
        while q >= 0:
            if (ps[q] < below) if s > 0 else (ps[q] > below): return ps[q]
            q -= 1
            if q < 0: break
        return np.nan
    out = []
    for sn, f in SETUPS.items():
        S = E[f(E)]
        for stn in ('S1', 'S2', 'S3'):
            for xn in ('X1', 'X3', 'X4'):
                for re in ('なし', 'あり'):
                    busy = {1: np.datetime64('1970-01-01'), -1: np.datetime64('1970-01-01')}; last = {1: -1e18, -1: -1e18}
                    for r in S.itertuples():
                        s = r.s; t0 = np.datetime64(r.te); j = int(np.searchsorted(T15, t0, side='left'))
                        if j >= len(C) - 1 or T15[j] != t0 or t0 < busy[s]: continue
                        if re == 'なし' and r.tj - last[s] < 720: continue
                        en = C[j] + s * SPREAD[sym]; ext = r.low if s > 0 else -r.low; imp = r.A if s > 0 else -r.A
                        if stn == 'S3':
                            sw = last_swing('H4', s, T15[j], en)
                            if np.isnan(sw): continue
                            sl = sw - s * 0.2 * A1[j]
                        else: sl = ext - s * (0.2 if stn == 'S1' else 1.0) * A1[j]
                        R = s * (en - sl)
                        if not R > 0: continue
                        tf = 'H1' if xn == 'X1' else 'H4'; (lt, lp), (ht, hp) = SW[tf]
                        best = 0.0; stop = sl; ex = None; k = j + 1; end = min(len(C) - 1, j + 30 * 96); on = False
                        while k <= end:
                            if (L[k] <= stop) if s > 0 else (H[k] >= stop): ex = stop; break
                            best = max(best, s * ((H[k] if s > 0 else L[k]) - en) / R)
                            if not on: on = (best >= 1.0) if xn != 'X4' else (s * (C[k] - imp) > 0)
                            if on:
                                if s > 0:
                                    q = np.searchsorted(lt, T15[k], side='right') - 1
                                    if q >= 0 and lp[q] < C[k] and lp[q] > stop: stop = lp[q]
                                else:
                                    q = np.searchsorted(ht, T15[k], side='right') - 1
                                    if q >= 0 and hp[q] > C[k] and hp[q] < stop: stop = hp[q]
                            k += 1
                        if ex is None: ex = C[min(k, len(C) - 1)]
                        busy[s] = T15[min(k, len(C) - 1)]; last[s] = r.tj
                        out.append(dict(sym=sym, setup=sn, stop=stn, exit=xn, re=re, te=r.te, R=s * (ex - en) / R, risk=R * 1e4, ok=r.ok, in_win=r.in_win, aid=r.aid))
    return out
if __name__ == '__main__':
    Tr = pd.DataFrame(run('EURUSD') + run('GBPUSD')); Tr.to_pickle('ctl_bt2_trades.pkl')
    Tr['期'] = np.where(Tr.te < '2021-12-01', 'a', np.where(Tr.te < '2024-07-01', 'b', 'c'))
    def summ(X):
        eq = X.sort_values('te').R.cumsum(); w = X.R[X.R > 0].sum(); l_ = -X.R[X.R < 0].sum(); W = X[X.in_win]
        return pd.Series(dict(回数_年=round(len(X) / 7.5, 1), 勝率=round((X.R > 0).mean() * 100), 平均R=round(X.R.mean(), 2), 合計R=round(X.R.sum(), 1), PF=round(w / l_, 2) if l_ else np.nan,
                              最大DD=round((eq.cummax() - eq).max(), 1), 未使用19_21=round(X.R[X['期'] == 'a'].sum(), 1), 前半21_24=round(X.R[X['期'] == 'b'].sum(), 1), 後半24_26=round(X.R[X['期'] == 'c'].sum(), 1),
                              エリア内平均R=round(W.R[W.ok].mean(), 2), エリア外平均R=round(W.R[~W.ok].mean(), 2), 損切りpips=round(X.risk.median(), 1)))
    pd.set_option('display.width', 300); pd.set_option('display.max_rows', 200)
    G = Tr.groupby(['sym', 'setup', 'stop', 'exit', 're']).apply(summ)
    G.to_pickle('ctl_bt2_summary.pkl'); print(G.to_string())
