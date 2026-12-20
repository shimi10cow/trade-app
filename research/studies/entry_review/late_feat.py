"""What does an EA see at a 'too late' entry (3-14 days after the area) vs an in-area entry?  Only closed bars before the entry."""
import sys, pandas as pd, numpy as np
from rvlib import bars
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
T = pd.read_pickle(f'{sym}_compare.pkl'); m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
def prep(X, k=2):
    X['ma20'] = X.c.rolling(20).mean(); X['ma75'] = X.c.rolling(75).mean()
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); X['atr'] = tr.rolling(14).mean()
    sh = X.h == X.h.rolling(2 * k + 1, center=True).max(); sl = X.l == X.l.rolling(2 * k + 1, center=True).min()
    X['swh'] = X.h.where(sh).shift(k).ffill(); X['swl'] = X.l.where(sl).shift(k).ffill()
    X['swh2'] = X.h.where(sh).dropna().shift(1).reindex(X.index).shift(k).ffill(); X['swl2'] = X.l.where(sl).dropna().shift(1).reindex(X.index).shift(k).ffill()
    up = (X.swh > X.swh2) & (X.swl > X.swl2); dn = (X.swh < X.swh2) & (X.swl < X.swl2)
    X['dow'] = np.where(up, 1, np.where(dn, -1, 0))
    # bars since the Dow state became what it is now / new highs (lows) since then
    st = X.dow.ne(X.dow.shift()).cumsum(); X['age'] = X.groupby(st).cumcount()
    X['nh'] = X.swh.ne(X.swh.shift()).astype(int).groupby(st).cumsum(); X['nl'] = X.swl.ne(X.swl.shift()).astype(int).groupby(st).cumsum()
    X['hi60'] = X.h.rolling(60).max(); X['lo60'] = X.l.rolling(60).min()
    return X
H4, D1 = prep(m.resample('4h').agg(agg).dropna()), prep(m.resample('1D').agg(agg).dropna())
e4, ed = H4.index + pd.Timedelta(hours=4), D1.index + pd.Timedelta(days=1)
def f(r):
    b = H4[e4 <= r.t].iloc[-1]; d = D1[ed <= r.t].iloc[-1]; s = r.side
    return pd.Series({'H4ダウ順(1)/混(0)/逆(-1)': s * b.dow, 'H4ダウ状態が続いた本数': b.age if s * b.dow > 0 else 0,
                      'H4 順方向の高値(安値)更新回数': (b.nh if s > 0 else b.nl) if s * b.dow > 0 else 0,
                      'H4 60本レンジの中の位置(順方向=1)': ((b.c - b.lo60) / (b.hi60 - b.lo60)) if s > 0 else ((b.hi60 - b.c) / (b.hi60 - b.lo60)),
                      '日足ダウ順(1)/混(0)/逆(-1)': s * d.dow, '日足 MA20-MA75 (ATR)': s * (d.ma20 - d.ma75) / d.atr,
                      'H4 MA20からの距離(ATR)': s * (b.c - b.ma20) / b.atr})
F = T.apply(f, axis=1); T = pd.concat([T, F], axis=1)
grp = {'中': T.pos.str[0] == '1', '遅すぎ(3〜14日後)': T.pos.str[0] == '5', '無関係': T.pos.str[0] == '7', '逆方向エリア中': T.pos.str[0] == '6'}
print(pd.DataFrame({k: T[v][F.columns].mean() for k, v in grp.items()}).round(2).to_string())
print('\nH4 ダウの状態別（エリアを引いた期間の EA 全部）')
print(T.groupby('H4ダウ順(1)/混(0)/逆(-1)').apply(lambda x: pd.Series({'回数': len(x), '中': (x.pos.str[0] == '1').sum(), '遅すぎ': (x.pos.str[0] == '5').sum(), '平均R': round(x.R.mean(), 2), '合計R': round(x.R.sum(), 1)})).to_string())
T.to_pickle(f'{sym}_late.pkl')
