"""How are the user's trendlines drawn? span, slope, anchor = which kind of swing (pivot strength = bars on each side it stays the extreme), touches, how long until broken."""
import sys, json, glob, numpy as np, pandas as pd
from rvlib import bars, server_to_jst_min
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
out = []
for tfn, rule in (('H4', '4h'), ('D1', '1D')):
    X = m.resample(rule).agg(agg).dropna(); tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); X['atr'] = tr.rolling(14).mean()
    tjx = server_to_jst_min(X.index); bar = {'H4': 240, 'D1': 1440}[tfn]
    for f in glob.glob(f'dbdump/areas/{sym}-*.json'):
        o = json.load(open(f))
        for x in o.get('data', o)['objs']:
            if x['type'] != 't' or x.get('tf') != tfn: continue
            (ta, pa), (tb, pb) = sorted([(x['t1'], x['p1']), (x['t2'], x['p2'])]); s = 1 if pb > pa else -1
            ia = int(np.argmin(abs(tjx - ta))); ib = int(np.argmin(abs(tjx - tb))); at = X.atr.values[ib]
            def strength(i):     # how many bars each side the anchor bar's low (high) stays the extreme
                v = X.l.values if s > 0 else X.h.values; k = 0
                while i - k - 1 >= 0 and i + k + 1 < len(v) and (s * (v[i - k - 1] - v[i]) >= 0) and (s * (v[i + k + 1] - v[i]) >= 0): k += 1
                return k
            # anchor near the price? distance of anchor price to the bar extreme
            ex = (X.l.values if s > 0 else X.h.values)
            line = lambda i: pa + (pb - pa) * (tjx[i] - ta) / (tb - ta)
            j = ib + 1; touches = 0
            while j < len(X) and s * (X.c.values[j] - line(j)) > 0:
                if abs(ex[j] - line(j)) <= 0.3 * X.atr.values[j]: touches += 1
                j += 1
            out.append(dict(tf=tfn, side='買' if s > 0 else '売', 長さ_本=ib - ia, 傾き_ATR本=abs(pb - pa) / at / max(ib - ia, 1),
                            支点1強さ=strength(ia), 支点2強さ=strength(ib), 支点ずれ_ATR=abs(ex[ia] - pa) / at, 以降タッチ=touches, 割るまで_本=j - ib,
                            二点目の間の安値割れ=int(any(s * (ex[k] - line(k)) < -0.2 * at for k in range(ia + 1, ib)))))
D = pd.DataFrame(out); pd.set_option('display.width', 250)
print(D.groupby('tf').describe(percentiles=[.25, .5, .75]).T.round(2).loc[lambda d: d.index.get_level_values(1).isin(['count', '25%', '50%', '75%'])].to_string())
