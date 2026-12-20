"""Trade list v3 for the review page (EURUSD, 2021-12 onward).  After the review of V1-V18:
  entry = v2 (A/B env + M15 stoch, daily leg run <= 4 ATR(D1), M15 pullbacks <= 2, overlap >= 2), stop as v2.
  exit  = H4 swing trail from +1R, switching to the H1 swing trail once an M15 close is > 4 ATR(H4) above H4 SMA20 (ext@4)
          and the trade has reached +4R (v3.1, after N37/N38 were cut short by an early switch).
  x2/R2 = the v2 exit (H4 trail all the way) for comparison.  flag '大きい調整の途中' = inside a bigger H1 decline (redo3 大きい調整中).
Ids are kept from the v2 list.  python3 newea_v3.py EURUSD"""
import sys, json, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import redo3 as R3
from wave_an import OV
from rvlib import server_to_jst_min
WS = R3.WS; CE = WS.CE; n = CE.n; T15 = CE.T15; sym = CE.sym; H4 = R3.H4; iH4 = R3.iH4
F = R3.F; X = F[(F.日足_伸び <= 4) & (F.重なり >= 2) & (F.押し回数 <= 2)].sort_values('t')
def sim(r, ext=None, minR=4):
    hi, lo, cl, sw = WS.SD[r.s][0], WS.SD[r.s][1], WS.SD[r.s][2], WS.SD[r.s][9]
    sn = 'H4a' if r.日足_H4押し <= 1 else 'P2'; sl = WS.stop(r, r.t, r.en, r.c_lo, sn); R = r.en - sl
    ma = H4.ma20.values if r.s > 0 else -H4.ma20.values; at4 = H4.atr.values
    best = 0; st = sl; k = r.t + 1; end = min(n - 1, r.t + 20 * 96); ex = None; path = []; sw_k = None
    while k <= end:
        if lo[k] <= st: ex = st; break
        best = max(best, (hi[k] - r.en) / R)
        if ext and sw_k is None and best >= minR and iH4[k] >= 0 and cl[k] - ma[iH4[k]] > ext * at4[iH4[k]]: sw_k = k
        if best >= 1.0:
            lt, lp = sw['X1' if sw_k is not None else 'X3']; q = np.searchsorted(lt, T15[k], side='right') - 1
            if q >= 0 and lp[q] < cl[k] and lp[q] > st: st = lp[q]; path.append((k, st))
        k += 1
    if ex is None: ex = cl[min(k, n - 1)]
    return dict(R=(ex - r.en) / R, k=min(k, n - 1), ex=ex, sl=sl, sn=sn, mfe=best, path=path, sw=sw_k)
old = json.load(open('review/data/newea_EURUSD_v2.json'))['trades']; OLD = {(o['t'], o['s']): o for o in old}
cut = int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp('2021-12-01')]))[0])
J = lambda k: int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp(T15[k])]))[0])
out = []
for r in X.itertuples():
    if r.tj < cut: continue
    d = sim(r, ext=4); d2 = sim(r); f = (lambda v: v) if r.s > 0 else (lambda v: -v)
    o = OLD[(int(r.tj), int(r.s))]
    flag = [g for g in o['flag'] if g != '新しく入ったトレード'] + (['大きい調整の途中'] if r.大きい調整中 else [])
    out.append(dict(o, x=round(f(d['ex']), 5), xt=J(d['k']), R=round(d['R'], 2), x2=round(f(d2['ex']), 5), xt2=J(d2['k']), R2=round(d2['R'], 2),
                    mfe=round(d['mfe'], 1), trail=[[J(k), round(f(v), 5)] for k, v in d['path']], swt=J(d['sw']) if d['sw'] else None, flag=flag,
                    big=bool(r.大きい調整中), push=round(r.押しATR_H1, 1)))
json.dump({'rule': 'v3.1', 'from': '2021-12-01', 'gone': json.load(open('review/data/newea_EURUSD_v2.json'))['gone'], 'trades': out}, open(f'review/data/newea_{sym}.json', 'w'), ensure_ascii=False)
R = np.array([o['R'] for o in out]); R2 = np.array([o['R2'] for o in out]); B = np.array([o['big'] for o in out])
print('trades', len(out), 'v3 sumR', round(R.sum(), 1), 'win', round((R > 0).mean() * 100), '| v2 exit sumR', round(R2.sum(), 1),
      '| switched', sum(o['swt'] is not None for o in out), '| big', B.sum(), 'big sumR', round(R[B].sum(), 1), 'winrate', round((R[B] > 0).mean() * 100))
for o in out:
    if abs(o['R'] - o['R2']) > 0.3: print(o['id'], o['R2'], '->', o['R'], 'mfe', o['mfe'])
