"""Summary of wave.py: precision (share inside a same-side area, time only) and R (P2 stop, X3 exit) per feature bin, then filters and overlap count."""
import numpy as np, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
OV = ['H4水平線', '日足水平線', 'H4MA', 'H4確立TL', 'フィボ']
def st(X, col='P2X3'):
    W = X[X.in_win]; p = [X[col][(X.te >= a) & (X.te < b)].sum() for a, b in (('2019', '2021-12-01'), ('2021-12-01', '2024-07-01'), ('2024-07-01', '2027'))]
    return pd.Series(dict(回数_年=round(len(X) / 7.5, 1), 精度=round(W.ok.mean() * 100) if len(W) else np.nan, 遅れ=round(W.late.mean() * 100) if len(W) else np.nan,
                          平均R=round(X[col].mean(), 2), 合計R=round(X[col].sum(), 1), 期=' / '.join(f'{v:+.1f}' for v in p), 最低期=round(min(p), 1)))
def main():
    for sym in ('EURUSD', 'GBPUSD'):
      F = pd.read_pickle(f'{sym}_wave.pkl'); F['重なり'] = F[OV].sum(axis=1)
      F['余地'] = pd.cut(F.余地_R.fillna(99), [-1, 1, 2, 4, 98, 100], labels=['<1R', '1-2R', '2-4R', '4R+', '先に線なし'])
      F['波'] = F.H4番目.clip(upper=4).astype(str).replace({'4': '4+'}); F['押し'] = F.押し回数.clip(upper=3).astype(str).replace({'3': '3+'})
      F['伸び'] = pd.cut(F.伸び_H4ATR, [-99, 1, 2, 3, 5, 99], labels=['<1', '1-2', '2-3', '3-5', '5+'])
      print(f'\n■■ {sym}   全体'); print(st(F).to_frame().T.to_string(index=False))
      for c in ['波', '押し', '伸び', '余地', '日足MA', '日足ダウ'] + OV + ['重なり']:
          G = F.groupby(c, observed=True).apply(st).reset_index(); print(f'-- {c}'); print(G.to_string(index=False))
      F.to_pickle(f'{sym}_wave_an.pkl')

if __name__ == '__main__': main()
