import sys, io, contextlib; sys.path.insert(0, '.'); sys.argv = ['x', 'EURUSD']
import numpy as np, pandas as pd
src = open('mgmt.py').read().split('rows = []')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
rows = []
for w, ok in (('new', 'ok_new'), ('old', 'ok_old')):
    Y = E[E['win_' + w] & E[ok]]
    for tf in ('H1', 'M15'):
        Z = Y[Y.tf == tf]
        for sn in ('S1', 'S3'):
            for ex in ('T2', 'T3', 'H1', 'H4', 'v31'):
                R = []
                for r in Z.itertuples():
                    en = WS.SD[r.s][2][r.t] + SPR; sl = r.low - {'S1': A1[r.t], 'S3': A4[r.t]}[sn]
                    R.append(sim(r.s, r.t, en, sl, ex) if en - sl > 0 else np.nan)
                R = np.array(R); rows.append(dict(期間=w, tf=tf, 損切り=sn, 決済=ex, n=len(R), 勝率=round(np.nanmean(R > 0) * 100), 平均R=round(np.nanmean(R), 2)))
print(pd.DataFrame(rows).pivot_table(index=['tf', '損切り', '決済'], columns='期間', values=['勝率', '平均R']).to_string())
