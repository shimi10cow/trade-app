# 1/1 tlamp: あなた「距離（時間）だけじゃなくて、2 点の間でどれだけ大きな山（値幅）が動いているかも大事。言語化できるか考えて」
#  H1 の推進 TL の 2 点の間の山の大きさ：買いの線（安値 2 点）なら 2 点の間の一番高い高値 − 高い方の点、売りなら逆。H1 の ATR（14）と ATR4 で割る。
#  amp(sym, tl, v) → (時間, 山 ÷ H1 ATR, 山 ÷ ATR4)。足は scratchpad の {SYM}_long_server.pkl（ページと同じ JST の分）。
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/s/784052288241/scratchpad'); from rvlib import server_to_jst_min
_C = {}
def bars(sym):
    if sym not in _C:
        m = pd.read_pickle(f'/tmp/claude-0/s/784052288241/scratchpad/{sym}_long_server.pkl')
        def tf(r):
            X = m.resample(r).agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna(); J = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index)))
            tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))).rolling(14).mean().values
            return J, X.h.values, X.l.values, tr
        _C[sym] = (tf('1h'), tf('4h'))
    return _C[sym]
def amp(sym, g, v):
    (J, H, L, A1), (J4, _, _, A4) = bars(sym)
    a, b = J.searchsorted(g['t1']), J.searchsorted(g['t2'], 'right')
    if b <= a + 1: return (g['t2'] - g['t1']) / 60, 0.0, 0.0
    if v > 0: x = H[a:b].max() - max(g['p1'], g['p2'])
    else: x = min(g['p1'], g['p2']) - L[a:b].min()
    i = max(0, a - 1); i4 = max(0, J4.searchsorted(g['t2']) - 1)
    return (g['t2'] - g['t1']) / 60, x / A1[i], x / A4[i4]
