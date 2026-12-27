"""R of setups A / B (timing = M15 correction-TL break) with chart-based stops and exits used by the live EAs.
Entry: close of the break bar (M15). Spread charged at entry.  One position per side; signals 12h apart.
Stops : S1 = correction extreme -/+ 0.2 ATR(H1) (RM style)   S2 = correction extreme -/+ 1.0 ATR(H1) (C / L / A style)
Exits : X1 = H1 swing trail from +1R (C / L / A)   X2 = M15 swing trail from +2R (RM)   X3 = H4 swing trail from +1R (DB-like); 20 days max.
Periods: 2019-06..2021-11 (no areas drawn = untouched), 2021-12..2024-06, 2024-07..2026-12.   python3 ctl_bt.py"""
import numpy as np, pandas as pd
from rvlib import bars
SPREAD = {'EURUSD': 0.00010, 'GBPUSD': 0.00015}
SETUPS = {'A 初動型': lambda E: (E['TL割れ後'] == 0) & (E['日足MA差'] < -0.03),
          'B 浅い押し型': lambda E: (E['TL割れ後'] == 0) & (E['押しの深さ'] < 0.32)}
def swings(X, dur, k=2):
    h, l = X.h.values, X.l.values; n = len(X); ph = np.zeros(n, bool); pl = np.zeros(n, bool)
    for i in range(k, n - k): ph[i] = h[i] >= h[i - k:i + k + 1].max(); pl[i] = l[i] <= l[i - k:i + k + 1].min()
    av = (X.index + dur).values
    ih = np.where(ph)[0]; il = np.where(pl)[0]
    return (av[np.minimum(il + k, n - 1)], l[il]), (av[np.minimum(ih + k, n - 1)], h[ih])
def atr(X):
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); return tr.rolling(14).mean()
if __name__ == '__main__':
    rows, trades_all = [], []
    for sym in ('EURUSD', 'GBPUSD'):
        m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
        H1 = m.resample('1h').agg(agg).dropna(); H4 = m.resample('4h').agg(agg).dropna()
        a1 = atr(H1); a1.index = a1.index + pd.Timedelta(hours=1); A1 = a1.reindex(m.index + pd.Timedelta(minutes=15), method='ffill').values
        SW = {'X1': swings(H1, pd.Timedelta(hours=1)), 'X2': swings(m, pd.Timedelta(minutes=15)), 'X3': swings(H4, pd.Timedelta(hours=4))}
        ACT = {'X1': 1.0, 'X2': 2.0, 'X3': 1.0}
        T15 = (m.index + pd.Timedelta(minutes=15)).values; H, L, C = m.h.values, m.l.values, m.c.values
        E = pd.read_pickle(f'{sym}_ctl.pkl'); E = E[E.tf == 'M15'].sort_values('te').reset_index(drop=True)
        for sn, f in SETUPS.items():
            S = E[f(E)]
            for stop_n, buf in (('S1', 0.2), ('S2', 1.0)):
                for xn in ('X1', 'X2', 'X3'):
                    (lt, lp), (ht, hp) = SW[xn]; busy = {1: np.datetime64('1970-01-01'), -1: np.datetime64('1970-01-01')}; last = {1: -1e18, -1: -1e18}
                    for r in S.itertuples():
                        s = r.s; j = int(np.searchsorted(T15, np.datetime64(r.te), side='left'))
                        if j >= len(C) - 1 or T15[j] != np.datetime64(r.te): continue
                        if np.datetime64(r.te) < busy[s] or r.tj - last[s] < 720: continue
                        ext = r.low if s > 0 else -r.low; en = C[j] + s * SPREAD[sym]
                        sl = ext - s * buf * A1[j]; R = s * (en - sl)
                        if not R > 0: continue
                        best = 0.0; stop = sl; ex = None; k = j + 1; end = min(len(C) - 1, j + 20 * 96)
                        while k <= end:
                            if (L[k] <= stop) if s > 0 else (H[k] >= stop): ex = stop; break
                            best = max(best, s * ((H[k] if s > 0 else L[k]) - en) / R)
                            if best >= ACT[xn]:
                                if s > 0:
                                    q = np.searchsorted(lt, T15[k], side='right') - 1
                                    if q >= 0 and lp[q] < C[k] and lp[q] > stop: stop = lp[q]
                                else:
                                    q = np.searchsorted(ht, T15[k], side='right') - 1
                                    if q >= 0 and hp[q] > C[k] and hp[q] < stop: stop = hp[q]
                            k += 1
                        if ex is None: ex = C[min(k, len(C) - 1)]
                        busy[s] = T15[min(k, len(C) - 1)]; last[s] = r.tj
                        trades_all.append(dict(sym=sym, setup=sn, stop=stop_n, exit=xn, te=r.te, s=s, R=s * (ex - en) / R, risk_pips=R * 1e4, ok=r.ok, in_win=r.in_win))
    Tr = pd.DataFrame(trades_all); Tr.to_pickle('ctl_bt_trades.pkl')
    Tr['期'] = np.where(Tr.te < '2021-12-01', '19-21未使用', np.where(Tr.te < '2024-07-01', '21-24前半', '24-26後半'))
    def summ(X):
        eq = X.sort_values('te').R.cumsum(); dd = (eq.cummax() - eq).max()
        w = X.R[X.R > 0].sum(); l_ = -X.R[X.R < 0].sum()
        return pd.Series(dict(回数_年=round(len(X) / 7.5, 1), 勝率=round((X.R > 0).mean() * 100), 平均R=round(X.R.mean(), 2), 合計R=round(X.R.sum(), 1), PF=round(w / l_, 2) if l_ else np.nan, 最大DD_R=round(dd, 1),
                              **{f'{p}_平均R': round(X.R[X['期'] == p].mean(), 2) for p in ('19-21未使用', '21-24前半', '24-26後半')}, 損切り幅pips=round(X.risk_pips.median(), 1)))
    pd.set_option('display.width', 300); pd.set_option('display.max_rows', 100)
    print(Tr.groupby(['sym', 'setup', 'stop', 'exit']).apply(summ).to_string())
    W = Tr[Tr.in_win]
    print('\nエリア内(直前含む) / エリア外 の平均R（2021-12〜）')
    print(W.groupby(['sym', 'setup', 'stop', 'exit', 'ok']).R.agg(['size', 'mean', 'sum']).round(2).unstack('ok').to_string())
