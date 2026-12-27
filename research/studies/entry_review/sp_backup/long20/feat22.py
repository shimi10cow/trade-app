"""What do the hand-drawn areas have in common at their start? (H4 / D1 state from closed bars only), vs every H4 bar of 2022."""
import json, pandas as pd, numpy as np
m = pd.read_csv('eu22/EURUSD.csv', parse_dates=['t']).set_index('t')
agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
H = m.resample('4h').agg(agg).dropna(); D = m.resample('1D').agg(agg).dropna()
def prep(X, k=2):
    for n in (20, 75, 200): X[f'ma{n}'] = X.c.rolling(n).mean()
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); X['atr'] = tr.rolling(14).mean()
    # swing points (fractal k bars each side), known only k bars later
    sh = (X.h == X.h.rolling(2 * k + 1, center=True).max()); sl = (X.l == X.l.rolling(2 * k + 1, center=True).min())
    X['swh'] = X.h.where(sh).shift(k).ffill(); X['swl'] = X.l.where(sl).shift(k).ffill()
    X['swh2'] = X.h.where(sh).dropna().shift(1).reindex(X.index).shift(k).ffill(); X['swl2'] = X.l.where(sl).dropna().shift(1).reindex(X.index).shift(k).ffill()
    return X
H = prep(H); D = prep(D)
def feats(t, side):
    """state at the last CLOSED H4 bar before t (server time); side 1 buy / -1 sell -> features written 'in the trade direction'."""
    h = H[H.index + pd.Timedelta(hours=4) <= t].iloc[-1]; d = D[D.index + pd.Timedelta(days=1) <= t].iloc[-1]
    s = side; c = h.c; f = {}
    f['H4 MA20の順側'] = s * (c - h.ma20) > 0
    f['H4 MA75の順側'] = s * (c - h.ma75) > 0
    f['H4 MA200の順側'] = s * (c - h.ma200) > 0
    f['H4 MAパーフェクトオーダー'] = s * (h.ma20 - h.ma75) > 0 and s * (h.ma75 - h.ma200) > 0
    f['H4 MA20がMA75の順側'] = s * (h.ma20 - h.ma75) > 0
    f['日足 MA20の順側'] = s * (d.c - d.ma20) > 0
    f['日足 MA75の順側'] = s * (d.c - d.ma75) > 0
    f['日足 MA20がMA75の順側'] = s * (d.ma20 - d.ma75) > 0
    f['H4 ダウ順行（高値・安値とも切り下げ/上げ）'] = (s < 0 and h.swh < h.swh2 and h.swl < h.swl2) or (s > 0 and h.swh > h.swh2 and h.swl > h.swl2)
    f['日足 ダウ順行'] = (s < 0 and d.swh < d.swh2 and d.swl < d.swl2) or (s > 0 and d.swh > d.swh2 and d.swl > d.swl2)
    f['H4 MA20から1ATR以内（押し・戻り中）'] = abs(c - h.ma20) <= h.atr
    f['H4 直近の押し安値/戻り高値を抜いた後'] = (s < 0 and c < h.swl2) or (s > 0 and c > h.swh2)
    f['直前20本(H4)で逆行して戻している'] = s * (c - (H.c[H.index <= h.name].iloc[-20:].min() if s > 0 else H.c[H.index <= h.name].iloc[-20:].max())) * -1 < 0
    return f
J = lambda mm: pd.Timestamp('1970-01-01') + pd.Timedelta(minutes=mm)
tosrv = lambda tj: tj - pd.Timedelta(hours=6 if 4 <= tj.month <= 10 else 7)
o = json.load(open('dbdump/areas/EURUSD-2022.json')); o = o.get('data', o)['objs']
A = []
for x in o:
    if x['type'] not in ('eb', 'es'): continue
    t2 = x.get('t2', x['t1']); A.append((1 if x['type'] == 'eb' else -1, tosrv(J(min(x['t1'], t2))), tosrv(J(max(x['t1'], t2))), min(x['p1'], x.get('p2', x['p1'])), max(x['p1'], x.get('p2', x['p1']))))
A.sort(key=lambda a: a[1])
rows = [feats(a[1], a[0]) for a in A]
# baseline: every H4 bar of 2022, both directions
base = []
for t in H.index[(H.index >= '2022-01-01') & (H.index < '2023-01-01')]:
    for s in (1, -1): base.append(feats(t + pd.Timedelta(hours=4), s))
F = pd.DataFrame(rows).astype(float); Bf = pd.DataFrame(base).astype(float)
out = pd.DataFrame({'エリア開始時(%)': F.mean() * 100, '全H4足(%)': Bf.mean() * 100}); out['差'] = out.iloc[:, 0] - out.iloc[:, 1]
print(f'areas {len(A)}'); print(out.round(0).sort_values('差', ascending=False).to_string())
print('\nper area (1 = yes)'); F.index = [f"{'買' if a[0] > 0 else '売'}{a[1]:%m-%d}" for a in A]; print(F.astype(int).T.to_string())
# EA timing: first same-direction EA entry in / near each area
T = pd.read_pickle('eu22/trades.pkl')
print('\nEA timing (first same-direction entry from area start to area end + 2 days)')
for s, a, b, lo, hi in A:
    x = T[(T.side == s) & (T.t >= a - pd.Timedelta(days=2)) & (T.t <= b + pd.Timedelta(days=2))].sort_values('t')
    best = hi if s < 0 else lo; L = (b - a).total_seconds() / 3600
    if not len(x): print(f"{'買' if s > 0 else '売'} {a:%m-%d %H}時 ({L:.0f}h)  なし"); continue
    r = x.iloc[0]; lag = (r.t - a).total_seconds() / 3600
    print(f"{'買' if s > 0 else '売'} {a:%m-%d %H}時 ({L:.0f}h)  最初 {r.key.split('@')[0]:3s} {r.t:%m-%d %H}時  開始から{lag:+.0f}h（エリアの{lag / L * 100:.0f}%地点）  価格 {'枠内' if lo <= r.entry <= hi else '枠外'}  {r.R:+.1f}R")
