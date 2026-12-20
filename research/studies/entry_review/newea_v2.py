"""Trade list v2 for the review page (EURUSD, 2021-12 onward).  Rule v2 (after the review of N1-N25):
  A or B env + M15 stoch (wave.py signals) + daily leg run <= 4 ATR(D1) + M15 pullbacks in the H4 leg <= 2 + overlap >= 2 (the H4 wave count is dropped)
  stop: corr. low - 1 ATR(H4) if no confirmed H4 swing low since the daily leg low (very early), else corr. low - 1 ATR(H1); H4 swing trail from +1R; every signal.
Trades also in the v1 list keep their id (N..) so the saved review marks stay attached; new trades get V1, V2, ...
python3 newea_v2.py EURUSD"""
import sys, json, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import wave_sim as WS
from wave_an import OV
from rvlib import areas, server_to_jst_min
CE = WS.CE; n = CE.n; T15 = CE.T15; sym = CE.sym
F = WS.F.copy(); F['重なり'] = F[OV].sum(axis=1); F['tj'] = server_to_jst_min(pd.DatetimeIndex(F.te))
X = F[(F.日足_伸び <= 4) & (F.重なり >= 2) & (F.押し回数 <= 2)].sort_values('t')
def sim(r, alt=None):
    hi, lo, cl, sw = WS.SD[r.s][0], WS.SD[r.s][1], WS.SD[r.s][2], WS.SD[r.s][9]
    sn = 'H4a' if r.日足_H4押し <= 1 else 'P2'; sl = WS.stop(r, r.t, r.en, r.c_lo, sn); R = r.en - sl
    best = 0; st = sl; k = r.t + 1; end = min(n - 1, r.t + 20 * 96); ex = None; path = []
    while k <= end:
        if lo[k] <= st: ex = st; break
        best = max(best, (hi[k] - r.en) / R)
        if best >= 1.0:
            tf = 'X1' if (alt and best >= alt) else 'X3'; lt, lp = sw[tf]; q = np.searchsorted(lt, T15[k], side='right') - 1
            if q >= 0 and lp[q] < cl[k] and lp[q] > st: st = lp[q]; path.append((k, st))
        k += 1
    if ex is None: ex = cl[min(k, n - 1)]
    return dict(R=(ex - r.en) / R, k=min(k, n - 1), ex=ex, sl=sl, sn=sn, mfe=best, path=path)
old = json.load(open('review/data/newea_EURUSD.json'))['trades']; OLD = {(o['t'], o['s']): o['id'] for o in old}
A = areas(sym); a0 = min(a['a'] for a in A); b0 = max(a['b'] for a in A)
cut = int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp('2021-12-01')]))[0])
out = []; nv = 0; J = lambda k: int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp(T15[k])]))[0])
for r in X.itertuples():
    if r.tj < cut: continue
    d = sim(r); d2 = sim(r, alt=3); f = (lambda v: v) if r.s > 0 else (lambda v: -v)
    cls = '内' if r.ok else ('遅れ' if r.late else '外')
    flag = (['エリア外'] if cls == '外' else ['エリアの後（遅れ）'] if cls == '遅れ' else []) + (['エリア内で負け'] if cls == '内' and d['R'] <= 0 else [])
    oid = OLD.get((int(r.tj), int(r.s)))
    if not oid: nv += 1; flag = ['新しく入ったトレード'] + flag
    out.append(dict(id=oid or f'V{nv}', t=int(r.tj), xt=J(d['k']), s=int(r.s), e=round(f(r.en), 5), sl=round(f(d['sl']), 5), x=round(f(d['ex']), 5), R=round(d['R'], 2),
                    x2=round(f(d2['ex']), 5), xt2=J(d2['k']), R2=round(d2['R'], 2), mfe=round(d['mfe'], 1),
                    trail=[[J(k), round(f(v), 5)] for k, v in d['path']],
                    typ=f"日足の伸び {r.日足_伸び:.1f}ATR・{int(r.日足_日数)}日目", stop='押し安値−1ATR(H4)' if d['sn'] == 'H4a' else '押し安値−1ATR(H1)',
                    area=cls, flag=flag, why=[k for k in OV if getattr(r, k)], wave=int(r.H4番目), pb=int(r.押し回数)))
gone = sorted(set(OLD.values()) - {o['id'] for o in out}, key=lambda v: int(v[1:]))
json.dump({'rule': 'v2', 'from': '2021-12-01', 'gone': gone, 'trades': out}, open(f'review/data/newea_{sym}.json', 'w'), ensure_ascii=False)
print('trades', len(out), 'new', nv, 'kept', len(out) - nv, 'gone', gone, 'sumR', round(sum(o['R'] for o in out), 1))
