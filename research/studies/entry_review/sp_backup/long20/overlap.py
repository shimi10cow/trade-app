"""How often do the new rule signals (with TL-break avoidance) coincide with existing EA entries (same side, within 24h)?"""
import sys, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import tl_avoid as V
from rvlib import trades
T = trades(V.sym); T = T[T.src == '本番']; T['s'] = np.where(T.side.astype(str).str.lower().str.startswith('b') | (T.side.astype(str) == '1'), 1, -1)
for name in ('TL型 (H4/日足TLタッチ・MA差0.8〜2.8・MA20+0.2ATR・H1ブレイク)', 'H1ブレイク＋H4 MA20>75順（素の形）'):
    f = V.rules[name]; D = V.TR.evaluate(lambda s: f(s) & ~V.AV[s]['H4'] & ~V.AV[s]['D1'])
    D['tj'] = V.tj[D.i]; ok = D.L.isin(['中', '直前'])
    hit = {}
    for k, g in T.groupby('key'):
        m = np.array([((g.s == r.s) & (abs(g.tj - r.tj) <= 1440)).any() for r in D.itertuples()]); hit[k] = m
    any_ = np.logical_or.reduce(list(hit.values()))
    print(f'\n■ {name}（回避あり） signals {len(D)}  既存EAのどれかと24h以内に重なる: {any_.mean()*100:.0f}%  '
          f'（重なる時の精度 {ok[any_].mean()*100:.0f}% / 重ならない時の精度 {ok[~any_].mean()*100:.0f}%）')
    print('  EA別の重なり%: ' + '  '.join(f'{k} {v.mean()*100:.0f}%' for k, v in sorted(hit.items(), key=lambda x: -x[1].mean()) if v.mean() > 0.02))
