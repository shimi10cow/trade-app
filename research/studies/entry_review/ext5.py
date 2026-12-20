"""Is an EA entry 'too far' (extended) worse?  EURUSD EAs 2021-12 -> 2026-12, features from closed bars before the entry."""
import json, glob, pandas as pd, numpy as np
m = pd.read_csv('eu5/EURUSD.csv', parse_dates=['t']).set_index('t')
agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
def prep(X, k=2):
    X['ma20'] = X.c.rolling(20).mean()
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); X['atr'] = tr.rolling(14).mean()
    sh = X.h == X.h.rolling(2 * k + 1, center=True).max(); sl = X.l == X.l.rolling(2 * k + 1, center=True).min()
    X['swh'] = X.h.where(sh).shift(k).ffill(); X['swl'] = X.l.where(sl).shift(k).ffill()
    X['hi24'] = X.h.rolling(24).max(); X['lo24'] = X.l.rolling(24).min()
    d = X.c.diff(); up = d.clip(lower=0).rolling(14).mean(); dn = (-d.clip(upper=0)).rolling(14).mean(); X['rsi'] = 100 - 100 / (1 + up / dn)
    return X
H1 = prep(m.resample('1h').agg(agg).dropna()); H4 = prep(m.resample('4h').agg(agg).dropna())
i1 = H1.index + pd.Timedelta(hours=1); i4 = H4.index + pd.Timedelta(hours=4)
def feats(t, s):
    a = H1[i1 <= t].iloc[-1]; b = H4[i4 <= t].iloc[-1]
    return {'H1 MA20からの距離(ATR)': s * (a.c - a.ma20) / a.atr,
            'H4 MA20からの距離(ATR)': s * (b.c - b.ma20) / b.atr,
            'H4 直近の逆側スイングからの伸び(ATR)': ((b.c - b.swl) if s > 0 else (b.swh - b.c)) / b.atr,
            'H1 直近24本の高値(安値)からの押し(ATR)': ((a.hi24 - a.c) if s > 0 else (a.c - a.lo24)) / a.atr,
            'H1 RSI(順方向)': a.rsi if s > 0 else 100 - a.rsi}
T = pd.read_pickle('eu5/trades.pkl'); T = T[T.t >= '2021-12-01'].reset_index(drop=True)
F = pd.DataFrame([feats(r.t, r.side) for r in T.itertuples()]); T = pd.concat([T, F], axis=1)
# areas: their start and their middle (server time, approx.)
J = lambda mm: pd.Timestamp('1970-01-01') + pd.Timedelta(minutes=mm)
tosrv = lambda tj: tj - pd.Timedelta(hours=6 if 4 <= tj.month <= 10 else 7)
AR = []
for f in glob.glob('dbdump/areas/EURUSD-*.json'):
    o = json.load(open(f)); o = o.get('data', o)['objs']
    for x in o:
        if x['type'] in ('eb', 'es'):
            t2 = x.get('t2', x['t1']); a, b = tosrv(J(min(x['t1'], t2))), tosrv(J(max(x['t1'], t2))); s = 1 if x['type'] == 'eb' else -1
            AR.append(dict(s=s, a=a, b=b, lo=min(x['p1'], x.get('p2', x['p1'])), hi=max(x['p1'], x.get('p2', x['p1']))))
AS = pd.DataFrame([feats(r['a'], r['s']) for r in AR]); AM = pd.DataFrame([feats(r['a'] + (r['b'] - r['a']) / 2, r['s']) for r in AR])
print(f'EA trades {len(T)}  areas {len(AR)}\n')
print('median of each feature:  EA entries (win / lose)  vs  area start / area middle')
tab = pd.DataFrame({'EA 全体': F.median(), 'EA 勝ち': T[T.R > 0][F.columns].median(), 'EA 負け': T[T.R <= 0][F.columns].median(), 'エリア開始': AS.median(), 'エリア中間': AM.median()})
print(tab.round(2).to_string())
print('\nEA trades by quartile of each feature (Q1 = least extended ... Q4 = most)  avgR / win% / n')
for c in F.columns:
    q = pd.qcut(T[c].rank(method='first'), 4, labels=['Q1', 'Q2', 'Q3', 'Q4']) if 'RSI' not in c and '押し' not in c else pd.qcut(T[c].rank(method='first'), 4, labels=['Q1', 'Q2', 'Q3', 'Q4'])
    g = T.groupby(q).agg(n=('R', 'size'), avgR=('R', 'mean'), win=('R', lambda r: (r > 0).mean() * 100), lo=(c, 'min'), hi=(c, 'max'))
    early = T[T.t < '2024-06-01'].groupby(q[T.t < '2024-06-01']).R.mean(); late = T[T.t >= '2024-06-01'].groupby(q[T.t >= '2024-06-01']).R.mean()
    g['前半avgR'] = early; g['後半avgR'] = late
    print(f'\n[{c}]'); print(g.round(2).to_string())
T.to_pickle('eu5/trades_feat.pkl')
