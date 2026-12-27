"""Same match test as tl_match2.py, for the live EA's trendlines (mt5_ea/live/eas/tlines.build: HL on H4, DL on D1)."""
import sys, os, json, glob, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/trade-app'); sys.path.insert(0, '/home/user/trade-app/research')
from env_recognition import dow_trend
from env_recognition.pivots import atr
from mt5_ea.live.eas import tlines
from rvlib import bars, server_to_jst_min
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
for tfn, rule, kw in (('H4', '4h', dict(early=True, h4c=None)), ('D1', '1D', dict(early=True, h4c=None, maxspan=60))):
    X = m.resample(rule).agg(agg).dropna().reset_index(); A = np.asarray(atr(X), float)
    R = dow_trend.run(X[['t', 'o', 'h', 'l', 'c']], tfn); Ls = tlines.build(X, R, A, tfn, **kw)
    tjx = server_to_jst_min(pd.DatetimeIndex(X.t))
    U = []
    for f in glob.glob(f'dbdump/areas/{sym}-*.json'):
        o = json.load(open(f)); U += [x for x in o.get('data', o)['objs'] if x['type'] == 't' and x.get('tf') == tfn]
    r = []; act = []
    for x in U:
        (ta, pa), (tb, pb) = sorted([(x['t1'], x['p1']), (x['t2'], x['p2'])]); s = 1 if pb > pa else -1
        idx = np.where((tjx >= tb) & (tjx <= tb + (5 if tfn == 'H4' else 15) * 1440))[0]; ok = []
        for i in idx:
            u = pa + (pb - pa) * (tjx[i] - ta) / (tb - ta)
            vs = [ln['anchor'][1] + ln['slope'] * (i - ln['anchor'][0]) for ln in Ls if ln['side'] == s and ln['valid'] <= i < ln['end']]
            ok.append(any(abs(v - u) <= 0.5 * A[i] for v in vs)); act.append(len(vs))
        r.append(np.mean(ok))
    r = np.array(r); print(f'本番の線 {tfn}: 一致率 {r.mean():.2f}  ほぼ一致 {(r > .5).sum()}/{len(r)}  （その時点で有効な同じ向きの線 平均 {np.mean(act):.1f} 本）')
