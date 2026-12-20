"""Sample of automatic ideal-entry zones (adverse 0.5, run 8 ATR(H4)) that do NOT touch a user area, 2021-12..2026-12, for the review page.
Writes review/data/ideal_EURUSD.json.  Run in long20 (needs EURUSD_ideal.pkl).  python3 ideal_review.py EURUSD"""
import sys, json; sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
from rvlib import bars, areas, server_to_jst_min
sym = 'EURUSD'; D = pd.read_pickle(f'{sym}_ideal.pkl'); G, Z = D['keep'][(0.5, 8)]; TJ = D['TJ']; A4 = D['A4']
m = bars(sym); H1 = m.resample('1h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna(); h, l, c = H1.h.values, H1.l.values, H1.c.values
AR = areas(sym); w0 = min(x['a'] for x in AR) - 2880; w1 = max(x['b'] for x in AR)
hit = lambda z: any(x['s'] == z['s'] and z['a'] <= x['b'] and z['b'] >= x['a'] - 2880 for x in AR)
Zw = [z for z in Z if w0 <= z['a'] <= w1]; out_ = [z for z in Zw if not hit(z)]
rng = np.random.default_rng(1); pick = sorted(rng.choice(len(out_), 24, replace=False))
rows = []
for k, q in enumerate(pick):
    z = out_[q]; i = z['i']; s = z['s']; e = c[i]; tg = e + s * 8 * A4[i]; sl = e - s * 0.5 * A4[i]
    fw = (h[i + 1:] >= tg) if s > 0 else (l[i + 1:] <= tg); ti = i + 1 + int(np.argmax(fw))
    rows.append(dict(id=f'Z{k + 1}', s=s, a=z['a'], b=z['b'], t=int(TJ[i]), tt=int(TJ[ti]), e=round(float(e), 5), tg=round(float(tg), 5), sl=round(float(sl), 5),
                     hrs=int(z['j'] - z['i'] + 1), days=round((ti - i) / 24, 1)))
json.dump({'rule': '逆行0.5・伸び8 ATR(H4)', 'total_out': len(out_), 'total': len(Zw), 'zones': rows}, open(f'review/data/ideal_{sym}.json', 'w'), ensure_ascii=False)
print('zones in window', len(Zw), 'outside areas', len(out_), 'picked', len(rows), pd.Series([pd.Timestamp(r['t'], unit='m').year for r in rows]).value_counts().sort_index().to_dict())
