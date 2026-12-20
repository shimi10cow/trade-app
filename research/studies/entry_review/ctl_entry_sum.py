"""Summary of ctl_entry.py: per pair, environment x trigger x stop x exit.  Robust = positive in all three periods (2019-21 untouched / 21-24 / 24-26)."""
import numpy as np, pandas as pd
from rvlib import areas, server_to_jst_min
pd.set_option('display.width', 300); pd.set_option('display.max_rows', 300)
TRN = {'E1': 'M15ダウ転換', 'E2': 'M15ストキャス', 'E3': 'H1ストキャス', 'E4': '調整TLブレイク'}
for sym in ('EURUSD', 'GBPUSD'):
    T = pd.read_pickle(f'{sym}_entry_trades.pkl'); A = areas(sym); a0 = min(a['a'] for a in A); b0 = max(a['b'] for a in A)
    T['tj'] = server_to_jst_min(pd.DatetimeIndex(T.te))
    T['in_win'] = (T.tj >= a0) & (T.tj <= b0)
    T['ok'] = [any(a['s'] == s and a['a'] - 2880 <= t <= a['b'] for a in A) for s, t in zip(T.s, T.tj)]
    T['期'] = np.where(T.te < '2021-12-01', 'a', np.where(T.te < '2024-07-01', 'b', 'c'))
    def summ(X):
        X = X.sort_values('te'); eq = X.R.cumsum(); w = X.R[X.R > 0].sum(); l_ = -X.R[X.R < 0].sum(); W = X[X.in_win]
        p = [X.R[X['期'] == k].sum() for k in 'abc']
        return pd.Series(dict(回数_年=round(len(X) / 7.5, 1), 勝率=round((X.R > 0).mean() * 100), 平均R=round(X.R.mean(), 2), 合計R=round(X.R.sum(), 1), PF=round(w / l_, 2) if l_ else np.nan,
                              最大DD=round((eq.cummax() - eq).max(), 1), 期19_21=round(p[0], 1), 期21_24=round(p[1], 1), 期24_26=round(p[2], 1), 最低の期=round(min(p), 1),
                              精度=round(W.ok.mean() * 100), エリア内R=round(W.R[W.ok].mean(), 2), エリア外R=round(W.R[~W.ok].mean(), 2), 損切りpips=round(X.risk.median(), 1)))
    G = T.groupby(['env', 'trig', 'stop', 'exit']).apply(summ).reset_index(); G['trig'] = G.trig.map(TRN)
    G.to_pickle(f'{sym}_entry_summary.pkl')
    print(f'\n■ {sym}  3期間すべてプラスのもの（合計R順）')
    print(G[G.最低の期 > 0].sort_values('合計R', ascending=False).head(12).to_string(index=False))
    print(f'  入り方ごとの最良（合計R）')
    print(G.sort_values('合計R', ascending=False).groupby(['env', 'trig']).head(1).sort_values(['env', '合計R'], ascending=[True, False]).to_string(index=False))
