"""20-year factor analysis of the base signals (A/B env + M15 stoch, all 1092) with the v3.1 stop/exit.  Run in long20.  python3 l20_factors.py EURUSD"""
import sys, io, contextlib; sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import long_an as L
F = L.F.copy(); F['R'] = [L.sim(r)[0] for r in F.itertuples()]
F['期'] = pd.cut(pd.DatetimeIndex(F.te).year, [2002, 2007, 2012, 2018, 2027], labels=['03-07', '08-12', '13-18', '19-26'])
F.to_pickle('EURUSD_l20_F.pkl')
def tab(col, bins=None, labels=None):
    v = F[col] if bins is None else pd.cut(F[col], bins, labels=labels)
    g = F.groupby([v, '期'], observed=False).R
    t = pd.DataFrame({'回': g.size(), 'R': g.mean().round(2)}).unstack('期')
    t.columns = [f'{b}{a}' for a, b in t.columns]; t = t[[f'{p}{k}' for p in ('03-07', '08-12', '13-18', '19-26') for k in ('R', '回')]]
    t['全体R'] = F.groupby(v, observed=False).R.mean().round(2); t['全期+'] = (t[[c for c in t if c.endswith('R') and c != '全体R']] > 0).sum(axis=1)
    t.index = [f'{col}:{i}' for i in t.index]; return t
if __name__ == '__main__':
    pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
    T = pd.concat([tab('s'), tab('日足_伸び', [-1, 2, 4, 6, 99]), tab('日足_日数', [-1, 10, 25, 50, 999]), tab('日足_H4押し', [-1, 0, 1, 3, 99]),
                   tab('H4番目', [-1, 1, 2, 3, 99]), tab('伸び_H4ATR', [-99, 2, 4, 6, 99]), tab('押し回数', [-1, 0, 1, 2, 99]), tab('押しの深さ', [-1, .2, .38, .62, 9]),
                   tab('押しATR_H1', [-1, 1, 1.5, 2.5, 99]), tab('大きい調整中'), tab('日足MA'), tab('日足ダウ'), tab('重なり', [-1, 0, 1, 2, 9]),
                   *[tab(k) for k in ('H4水平線', '日足水平線', 'H4MA', 'H4確立TL', 'フィボ')]])
    print(T.to_string())
