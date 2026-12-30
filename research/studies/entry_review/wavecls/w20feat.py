# 12/29 records per entry of results/<WNAME>/wide.json (user: 直前の動き・まっすぐ度、ダウの高値安値を何回作ったか、TL・水平線をどれだけブレイクしているか、出入口の大きさ)
#  → results/<WNAME>/feat.json {"t0,v": {...}}. All known at the entry. ATR4 = the entry's a4. Bar time on the page = M15 close - 15.
#   imp12 : the 12 h move into the line before the touch (+ = toward the line, i.e. a buy came down)    er12: |net| / path of M15 closes, 12 h before the touch
#   fast2 : the biggest move into the line in any 2 h (8 bars) of the 12 h                               pts_in: M15 Dow points (page, 1.9 ATR7) from 12 h before the touch to the touch
#   pts_out: M15 Dow points from the touch to the entry                                                  brk: deepest beyond the ground line from the touch to the entry (wick, + = through)
#   pre24 : deepest beyond the ground line in the 24 h before the touch (+ = it was through the line)   pr : 出入口・ネック above the bottom (the run's nk)
#   tw    : hours from the touch to the entry
import json, os, sys, numpy as np, pandas as pd
SYM = os.environ.get('SYM', 'EURUSD')   # 12/30 通貨（初期 EURUSD、あなた「AUDUSD もユーロドルと全く同じで」）
SP = '/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0, SP); from rvlib import server_to_jst_min
W = os.environ['WNAME']; R = f'results/{W}'
m = pd.read_pickle(f'{SP}/{SYM}_long_server.pkl'); X = m.resample('15min').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
MJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index)) + 15); H, L, C = X.h.values, X.l.values, X.c.values; PT = MJ - 15
PV = json.load(open(f'{SP}/review/data/dow_{SYM}_M15.json'))['piv']; PVT = np.array([r[2] for r in PV])
TFJ = {tf: np.asarray(server_to_jst_min(pd.DatetimeIndex(m.resample(r).agg({'c': 'last'}).dropna().index)) + mn) for tf, r, mn in (('H1', '1h', 60), ('H4', '4h', 240), ('D1', '1D', 1440))}
BLM = {'H1': 60, 'H4': 240, 'D1': 1440}
def line(g, t):   # a TL as cand_v7's lv_at (LVFIX=1): linear in that TF's bar count, not in time (weekends skipped); t = M15 close times
    if 'p1' in g:
        tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'; J = TFJ[tf]
        a, b = J.searchsorted(g['t1'] + BLM[tf]), J.searchsorted(g['t2'] + BLM[tf]); k = J.searchsorted(t, 'right') - 1
        sl = (g['p2'] - g['p1']) / max(1, b - a); k0 = J.searchsorted(g['t0x'], 'right') - 1
        return g['lv'] + sl * (k - k0)   # anchored at the run's own touch price (lv) at the touch: only the slope comes from the two points
    return np.full(np.shape(t), g['p'], float) if np.ndim(t) else g['p']
out = {}
for e in json.load(open(f'{R}/wide.json')):
    v, t0, te, a4 = e['v'], e['t0'], e['te'], e['a4']; i0 = MJ.searchsorted(t0); ie = MJ.searchsorted(te); i12 = MJ.searchsorted(t0 - 720); i24 = MJ.searchsorted(t0 - 1440)
    c = C[i12:i0 + 1]; path = np.abs(np.diff(c)).sum()
    o = dict(imp12=round(float(-v * (c[-1] - c[0]) / a4), 2), er12=round(float(abs(c[-1] - c[0]) / path), 3) if path else 0.0,
             fast2=round(float(max((-v * (c[j + 8] - c[j]) for j in range(len(c) - 8)), default=0) / a4), 2),
             pts_in=int(((PVT >= PT[i12]) & (PVT <= PT[i0])).sum()), pts_out=int(((PVT > PT[i0]) & (PVT <= PT[ie])).sum()),
             tw=round((te - t0) / 60, 2), pr=(e.get('nk') or {}).get('pr'))
    gs = [dict(g, lv=e['lv'], t0x=t0) if 'p1' in g else g for g in (e.get('gx') or [])]
    if gs:
        ext = L if v > 0 else H
        def deep(a, b):
            if b <= a: return None
            return round(float(max((-v * (ext[a:b] - line(g, MJ[a:b]))).max() for g in gs) / a4), 2)
        o['brk'] = deep(i0 - 3, ie + 1); o['pre24'] = deep(i24, i0 - 3)   # the touch looks at the hour up to t0 (4 bars)
    out[f'{t0},{v}'] = o   # keyed by the touch: two touches can share one entry bar
json.dump(out, open(f'{R}/feat.json', 'w')); print(W, len(out))
