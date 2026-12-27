"""The user's idea: follow the trend while the H4 trend-side trendline holds; after it breaks, no more chasing (until a D1 trendline / new trend).
For every EA trade in the drawn period: the user's own trend-side TL (H4, then D1) at entry = alive / broken (closed through within 20 days) / none."""
import sys, json, glob, pandas as pd, numpy as np
from rvlib import bars, server_to_jst_min, SP
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
T = pd.read_pickle(f'{sym}_compare.pkl'); m = bars(sym)
H4 = m.resample('4h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna(); H4.index = pd.Index(server_to_jst_min(H4.index)); H4 = H4[H4.index > 0]
L = []
for f in glob.glob(f'{SP}/dbdump/areas/{sym}-*.json'):
    o = json.load(open(f)); L += [x for x in o.get('data', o)['objs'] if x['type'] == 't' and x.get('t2') is not None and x.get('tf') in ('H4', 'D1')]
def px(l, t): return l['p1'] + (l['p2'] - l['p1']) * (t - l['t1']) / ((l['t2'] - l['t1']) or 1)
def state(r, tf):
    best = None
    for l in L:
        if l['tf'] != tf: continue
        a, b = sorted((l['t1'], l['t2'])); k = (l['p2'] - l['p1']) / ((l['t2'] - l['t1']) or 1)
        if r.side * k <= 0 or b > r.tj or r.tj - b > 120 * 1440: continue       # trend-side line, both points before the entry, not too old
        W = H4[(H4.index > b) & (H4.index + 240 <= r.tj)]
        if not len(W): st = 'alive'
        else:
            lp = np.array([px(l, t) for t in W.index]); thr = r.side * (W.c.values - lp) < 0
            st = 'alive' if not thr.any() else ('broken' if (r.tj - W.index[np.argmax(thr)]) <= 20 * 1440 else 'old')
        if st == 'old': continue
        if best is None or b > best[1]: best = (st, b)
    return best[0] if best else 'none'
T['H4TL'] = T.apply(lambda r: state(r, 'H4'), axis=1); T['D1TL'] = T.apply(lambda r: state(r, 'D1'), axis=1)
g = lambda x: pd.Series({'回数': len(x), '勝率%': round((x.R > 0).mean() * 100), '平均R': round(x.R.mean(), 2), '合計R': round(x.R.sum(), 1), 'うち遅すぎ': (x.pos.str[0] == '5').sum(), 'うち中': (x.pos.str[0] == '1').sum()})
N = {'alive': 'まだ割れていない', 'broken': '割れた後（20日以内）', 'none': '線なし'}
print(f'user TLs: H4 {sum(l["tf"] == "H4" for l in L)}, D1 {sum(l["tf"] == "D1" for l in L)}')
print('\nH4 推進TL'); print(T.groupby(T.H4TL.map(N)).apply(g).to_string())
print('\nH4 推進TL が割れた後 × 日足推進TL'); x = T[T.H4TL == 'broken']; print(x.groupby(x.D1TL.map(N)).apply(g).to_string())
