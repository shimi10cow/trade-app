"""Timing check: how many TL-touch signals were really the line's 2nd point (line drawable only in hindsight)?  Rerun the TL rules with
established lines only (3rd point or later)."""
import sys, os, pickle, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import tl_avoid as V
from tl_avoid import H1, H4, D1, h4, c, TRIG, sym
from hull_tl import multi_tl3
TR = V.TR; n = len(c)
cache = f'{sym}_tl3.pkl'
if os.path.exists(cache): M3 = pickle.load(open(cache, 'rb'))
else:
    M3 = {}
    for s in (1, -1):
        ext = H1.l.values if s > 0 else H1.h.values
        def touch(X, pos, L):
            T = multi_tl3(X, L, s); atx = X.atr.values; out = np.zeros(n, bool)
            for i, t in enumerate(pos):
                if t < 0: continue
                for v, k, o, j in T[t]:
                    if s * (ext[i] - v) <= 0.3 * atx[t] and s * (c[i] - v) > 0: out[i] = True; break
            return out
        M3[s] = dict(h4tl=TR.within(touch(H4, TR.pos4, 60), 6), d1tl=TR.within(touch(D1, TR.posD, 60), 24))
    pickle.dump(M3, open(cache, 'wb'))
g = lambda s: s * (h4.ma20.values - h4.ma75.values) / h4.atr.values
trig = lambda s: TRIG['H1 戻り高値(押し安値)ブレイク'](s)
filt = lambda s: (g(s) >= .8) & (g(s) <= 2.8) & (s * (c - h4.ma20.values) / h4.atr.values > .2)
av = lambda s: ~V.AV[s]['H4'] & ~V.AV[s]['D1']
rows = []
for nm, f in {'旧TL（2点目も含む）H4/日足': lambda s: TR.B[s]['h4tl'] | TR.B[s]['d1tl'],
              '新TL（3点目以降のみ）H4/日足': lambda s: M3[s]['h4tl'] | M3[s]['d1tl'],
              '新TL H4のみ': lambda s: M3[s]['h4tl'], '新TL 日足のみ': lambda s: M3[s]['d1tl']}.items():
    for fn, ff in (('TLタッチ＋H1ブレイク', lambda s: True), ('＋MA条件', filt), ('＋MA条件＋TL割れ回避', lambda s: filt(s) & av(s)), ('＋TL割れ回避のみ', av)):
        D = TR.evaluate(lambda s: f(s) & trig(s) & ff(s)); p = lambda X: round(X.L.isin(['中', '直前']).mean() * 100) if len(X) else np.nan
        rows.append(dict(線=nm, 条件=fn, 回数_年=round(len(D) / 4.9, 1), 精度=p(D), 精度_22_24=p(D[D.is_train]), 精度_25_26=p(D[~D.is_train])))
# share of old touches that were only 2nd-point touches
for s in (1, -1):
    o = TR.B[s]['h4tl'] | TR.B[s]['d1tl']; nw = M3[s]['h4tl'] | M3[s]['d1tl']
    print(f"{'買' if s > 0 else '売'}: 旧TLタッチ時間のうち、3点目以降として成立していた割合 {(o & nw).sum() / o.sum() * 100:.0f}%")
pd.set_option('display.width', 250); print(pd.DataFrame(rows).to_string(index=False))
