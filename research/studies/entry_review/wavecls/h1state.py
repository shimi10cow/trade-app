# 12/29 (user: 「H1 の状態の数字を作って照らし合わせて」「20 と 75 の開きとか、トレンドがどれぐらい走ったか」): record only, from the last H1 bar closed at the entry.
#  run : (best H1 high since the start − start) / H1 ATR14, start = the lowest H1 low (sell: highest high) from the last time 20 was on the other side of 75
#        until the entry (the low the trend grew from), None before the cross.  runp: the same to the entry price.
#  gap : (20 − 75) in the entry direction / H1 ATR14.  d75: (entry price − 75) in the entry direction / H1 ATR14.  hx: hours since the cross.
#  → results/<WNAME>/h1state.json {"te,v": {...}}
import json, os, sys, numpy as np, pandas as pd
SYM = os.environ.get('SYM', 'EURUSD')   # 12/30 通貨（初期 EURUSD、あなた「AUDUSD もユーロドルと全く同じで」）
SP = '/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0, SP); from rvlib import server_to_jst_min
ER = '/home/user/trade-app/research/studies/entry_review'; W = os.environ.get('WNAME', 'full20')
m = pd.read_pickle(f'{SP}/{SYM}_long_server.pkl'); X = m.resample('1h').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
HJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index)) + 60); H, L, C = X.h.values, X.l.values, X.c.values
A1 = pd.Series(np.maximum(H - L, np.maximum(abs(H - np.r_[C[0], C[:-1]]), abs(L - np.r_[C[0], C[:-1]])))).rolling(14).mean().values
M20, M75 = pd.Series(C).rolling(20).mean().values, pd.Series(C).rolling(75).mean().values
def st(v, te, px):
    k = HJ.searchsorted(te, 'right') - 1; a = A1[k]; d = v * (M20 - M75)
    o = dict(gap=float(d[k] / a), d75=float(v * (px - M75[k]) / a), run=None, runp=None, hx=None)
    if d[k] <= 0: return o
    c = k
    while c > 0 and d[c - 1] > 0: c -= 1
    s = c - 1
    while s > 0 and d[s - 1] <= 0 and c - s < 500: s -= 1
    lo = L[s:k + 1].min() if v > 0 else H[s:k + 1].max(); i_lo = s + int(np.argmin(L[s:k + 1]) if v > 0 else np.argmax(H[s:k + 1]))
    best = H[i_lo:k + 1].max() if v > 0 else L[i_lo:k + 1].min()
    o.update(run=float(v * (best - lo) / a), runp=float(v * (px - lo) / a), hx=int(k - c))
    return o
out = {}
for e in json.load(open(f'{ER}/results/{W}/wide.json')):
    key = f"{e['te']},{e['v']}"
    if key not in out: out[key] = st(e['v'], e['te'], e['px'])
json.dump(out, open(f'{ER}/results/{W}/h1state.json', 'w')); print(W, len(out))
