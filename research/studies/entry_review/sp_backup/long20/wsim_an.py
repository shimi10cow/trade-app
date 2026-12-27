"""Summary of wave_sim.py: per entry x stop x exit x positions; win rate, R, DD, periods, in-area / out-of-area."""
import sys, numpy as np, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
W = pd.read_pickle(f'{sym}_wsim.pkl')
def st(X):
    X = X.sort_values('te'); r = X.R.values; eq = r.cumsum(); dd = (np.maximum.accumulate(eq) - eq).max() if len(r) else 0
    ls = m = 0
    for v in r: m = m + 1 if v <= 0 else 0; ls = max(ls, m)
    p = [X.R[(X.te >= a) & (X.te < b)].sum() for a, b in (('2019', '2021-12-01'), ('2021-12-01', '2024-07-01'), ('2024-07-01', '2027'))]
    I = X[X.in_win]
    return pd.Series(dict(回数_年=round(len(X) / 7.5, 1), 勝率=round((r > 0).mean() * 100), 平均R=round(r.mean(), 2), 合計R=round(r.sum(), 1), 最大DD=round(dd, 1), 連敗=ls,
        期=' / '.join(f'{v:+.0f}' for v in p), 最低期=round(min(p), 1), 内勝率=round((I.R[I.ok] > 0).mean() * 100), 内R=round(I.R[I.ok].mean(), 2), 外R=round(I.R[~I.ok].mean(), 2),
        損切りpips=round(X.risk.median(), 1), 損切りH4ATR=round(X.R_atr4.median(), 2)))
if __name__ == '__main__':
    G = W.groupby(['mode', 'stop', 'exit', 'pos']).apply(st).reset_index()
    print(G.sort_values('合計R', ascending=False).to_string(index=False))
