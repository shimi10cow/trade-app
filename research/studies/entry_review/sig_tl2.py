"""Narrow the TL candidates: cap the H4 MA20-75 gap (too stretched = late) and require price on the trend side of H4 MA20."""
import sys, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import sig_tl as S
from sig_tl import *
gap = lambda s: s * (h4.ma20.values - h4.ma75.values) / h4.atr.values
ENV['H4 MA差0.8〜2.8ATR'] = lambda s: (gap(s) >= 0.8) & (gap(s) <= 2.8)
ENV['H4 MA差0.8〜2.0ATR'] = lambda s: (gap(s) >= 0.8) & (gap(s) <= 2.0)
ENV['H4 MA20より0.2ATR以上順'] = lambda s: s * (c - h4.ma20.values) / h4.atr.values > 0.2
rows = []
for trig in ('H1 戻り高値(押し安値)ブレイク', 'H1 MA20を取り戻す', 'H1ストキャス 売られすぎから上向き'):
    for tl in ('H4TLタッチ反発(6h内)', 'H4TLタッチ or 日足TLタッチ', 'H4TL付近'):
        for extra in ([], ['H4 MA差0.8〜2.8ATR'], ['H4 MA差0.8〜2.0ATR'], ['H4 MA差0.8〜2.8ATR', 'H4 MA20より0.2ATR以上順'], ['H4 MA差0.8〜2.0ATR', 'H4 MA20より0.2ATR以上順']):
            e = [tl] + extra
            mb = TRIG[trig](1).copy(); ms = TRIG[trig](-1).copy()
            for x in e: mb &= ENV[x](1); ms &= ENV[x](-1)
            sc = score(mb, ms)
            if sc: rows.append({'タイミング': trig, '環境': '・'.join(e), **sc})
R = pd.DataFrame(rows).drop(columns='種類別的中'); pd.set_option('display.width', 300)
print(R.to_string(index=False))
