"""Rescore entries with the user-like auto TLs (multi_tl: H4 L=60 piv=3, D1 L=60 piv=3)."""
import sys, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
from sig_grid import *
from sig_grid import sym
from hull_tl import multi_tl
H4r = H4.copy(); D1r = D1.copy()
def tl_masks(X, L, piv, which):
    # for each H1 bar: the X bar it belongs to (forming) -> lines from closed bars only
    pos = np.searchsorted(X.index.values, H1.index.values, side='right') - 1
    res = {}
    for s in (1, -1):
        T = multi_tl(X, L, s, piv); at = X.atr.values
        touch = np.zeros(len(c), bool); near = np.zeros(len(c), bool)
        ext = H1.l.values if s > 0 else H1.h.values
        lo6 = pd.Series(ext).rolling(6, min_periods=1).min().values if s > 0 else pd.Series(ext).rolling(6, min_periods=1).max().values
        for i, t in enumerate(pos):
            if t < 0 or not T[t]: continue
            for v, k, o, j in T[t]:
                d = s * (c[i] - v) / at[t]
                if -0.2 <= d <= 1.0: near[i] = True
                if s * (lo6[i] - v) <= 0.3 * at[t] and d > 0: touch[i] = True
        res[s] = dict(near=near, touch=touch)
    return res
M4 = tl_masks(H4, 60, 3, 'H4'); MD = tl_masks(D1, 60, 3, 'D1')
ENV['H4TL付近'] = lambda s: M4[s]['near']; ENV['H4TLタッチ反発(6h内)'] = lambda s: M4[s]['touch']
ENV['日足TL付近'] = lambda s: MD[s]['near']; ENV['日足TLタッチ反発(6h内)'] = lambda s: MD[s]['touch']
ENV['H4TLタッチ or 日足TLタッチ'] = lambda s: M4[s]['touch'] | MD[s]['touch']
combos = []
for trig in TRIG:
    for e in (['H4TL付近'], ['H4TLタッチ反発(6h内)'], ['日足TL付近'], ['日足TLタッチ反発(6h内)'], ['H4TLタッチ or 日足TLタッチ'],
              ['H4 MA20>75順', 'H4TLタッチ反発(6h内)'], ['H4 MA20>75順', 'H4TL付近'], ['H4ダウ順', 'H4TLタッチ反発(6h内)'],
              ['H4 MA20>75順', 'H4TLタッチ or 日足TLタッチ'], ['H4ダウ順', 'H4TLタッチ or 日足TLタッチ'], ['H4 MA20>75順', '日足TLタッチ反発(6h内)'],
              ['H4 MA20>75順', 'H4自動推進TLの上(1ATR内)']):
        mb = TRIG[trig](1).copy(); ms = TRIG[trig](-1).copy()
        for x in e: mb &= ENV[x](1); ms &= ENV[x](-1)
        sc = score(mb, ms)
        if sc: combos.append({'タイミング': trig, '環境': '・'.join(e), **sc})
R = pd.DataFrame(combos); pd.set_option('display.width', 300)
R['score'] = R['中%'] * R['エリア的中%'] / 100
print(R.sort_values('score', ascending=False).drop(columns='score').to_string(index=False))
R.to_pickle(f'{sym}_sigtl.pkl')
