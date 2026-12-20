"""Redo 3 (review of V1-V18 on the v2 list).  Entry: V1/V2 'barely a pullback'; V9/V12 (and N20/N22/N24) 'already inside a bigger (H1-level) correction,
wait for its break'.  Exit: V5/V6/V7/V10/V11 'ran far (H4-level run) but gave most of it back' -- V6 went +6.8R then -1R inside 2 days
(no H4 swing low confirmed above the stop in time).
Entry features (buy side; sells mirrored):  押しATR_H1 = (corr. high - corr. low) / ATR(H1);  大きい調整中 = the highest H1 high of the last 40 H1 bars is
> corr. high + 0.5 ATR(H1) (the M15 pullback sits inside a bigger, still unbroken decline from a higher high).
Exits (from +1R the H4 swing trail as now, plus):  H1@K = switch to the H1 swing trail at +K R;  lock = at +3R stop >= +1R, at +5R stop >= +3R, at +8R >= +5R;
ext@k = switch to the H1 trail once price is > k ATR(H4) above H4 SMA20;  half = half H4, half H1@3.
python3 redo3.py EURUSD"""
import sys, json, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import wave_sim as WS
from wave_an import OV
from rvlib import server_to_jst_min
CE = WS.CE; n = CE.n; T15 = CE.T15; m = CE.m; sym = CE.sym; A1 = CE.A1
F = WS.F.copy(); F['重なり'] = F[OV].sum(axis=1); F['tj'] = server_to_jst_min(pd.DatetimeIndex(F.te))
agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
H1 = m.resample('1h').agg(agg).dropna(); H4 = m.resample('4h').agg(agg).dropna(); H4['ma20'] = H4.c.rolling(20).mean(); H4['atr'] = CE.atr(H4).values
iH4 = np.searchsorted(H4.index.values + np.timedelta64(4, 'h'), T15, side='right') - 1
rows = []
for r in F.itertuples():
    hi, lo = WS.SD[r.s][0], WS.SD[r.s][1]; h1h = H1.h.values if r.s > 0 else -H1.l.values
    i1 = CE.iH1[r.t]; a1 = A1[r.t]
    rows.append(dict(押しATR_H1=(hi[r.a] - r.c_lo) / a1, 大きい調整中=bool(h1h[max(0, i1 - 39):i1 + 1].max() > hi[r.a] + 0.5 * a1)))
F = pd.concat([F, pd.DataFrame(rows)], axis=1)
def sim(r, ex):
    hi, lo, cl, sw = WS.SD[r.s][0], WS.SD[r.s][1], WS.SD[r.s][2], WS.SD[r.s][9]
    sn = 'H4a' if r.日足_H4押し <= 1 else 'P2'; sl = WS.stop(r, r.t, r.en, r.c_lo, sn); R = r.en - sl
    ma = H4.ma20.values if r.s > 0 else -H4.ma20.values; at4 = H4.atr.values
    best = 0; st = sl; k = r.t + 1; end = min(n - 1, r.t + 20 * 96); out = None; low_tf = False
    while k <= end:
        if lo[k] <= st: out = st; break
        best = max(best, (hi[k] - r.en) / R)
        if ex.startswith('H1@') and best >= float(ex[3:]): low_tf = True
        if ex.startswith('ext@') and iH4[k] >= 0 and cl[k] - ma[iH4[k]] > float(ex[4:]) * at4[iH4[k]]: low_tf = True
        if best >= 1.0:
            lt, lp = sw['X1' if low_tf else 'X3']; q = np.searchsorted(lt, T15[k], side='right') - 1
            if q >= 0 and lp[q] < cl[k] and lp[q] > st: st = lp[q]
        if ex == 'lock':
            for a, b in ((3, 1), (5, 3), (8, 5)):
                if best >= a: st = max(st, r.en + b * R)
        k += 1
    if out is None: out = cl[min(k, n - 1)]
    return (out - r.en) / R
def run(X, ex):
    if ex == 'half': return [(a + b) / 2 for a, b in zip(run(X, 'H4'), run(X, 'H1@3'))]
    return [sim(r, ex) for r in X.itertuples()]
rv = pd.DataFrame(json.load(open('review/data/newea_EURUSD.json'))['trades'])
LOOK = {'N16', 'N17', 'N20', 'N22', 'N23', 'N24', 'V1', 'V2', 'V8', 'V9', 'V12'}; GOOD = {'N1', 'N2', 'N3', 'N4', 'N5', 'N7', 'N10', 'N12', 'N21', 'V3', 'V4', 'V13', 'V14', 'V15', 'V17', 'V18'}
RV = {(t, s): i for t, s, i in zip(rv.t, rv.s, rv.id)}
def ev(name, mask, ex='H4'):
    X = F[mask].sort_values('t'); r = np.array(run(X, ex)); te = X.te.values
    eq = r.cumsum(); p = [r[(te >= np.datetime64(a)) & (te < np.datetime64(b))].sum() for a, b in (('2019', '2021-12-01'), ('2021-12-01', '2024-07-01'), ('2024-07-01', '2027'))]
    I = X.in_win.values; ids = [RV.get((t, s)) for t, s in zip(X.tj, X.s)]
    return dict(条件=name, 決済=ex, 回数_年=round(len(r) / 7.5, 1), 精度=round(X.ok[I].mean() * 100), 勝率=round((r > 0).mean() * 100), 平均R=round(r.mean(), 2), 合計R=round(r.sum(), 1),
                最大DD=round((np.maximum.accumulate(eq) - eq).max(), 1), 期=' / '.join(f'{v:+.0f}' for v in p), 最低期=round(min(p), 1),
                気になる残=sum(i in LOOK for i in ids), 良い残=sum(i in GOOD for i in ids))
if __name__ == '__main__':
    pd.set_option('display.width', 260)
    v2 = (F.日足_伸び <= 4) & (F.重なり >= 2) & (F.押し回数 <= 2)
    k = F[v2].merge(rv[['t', 's', 'id']], left_on=['tj', 's'], right_on=['t', 's'])
    k['評価'] = np.where(k.id.isin(LOOK), '気になる', np.where(k.id.isin(GOOD), '良い', '')); print(k[k.評価 != ''][['id', '評価', '押しATR_H1', '大きい調整中', '押しの深さ']].round(2).sort_values('評価').to_string(index=False))
    rows = [ev('v2', v2)]
    for x in (1.0, 1.5, 2.0): rows.append(ev(f'v2・押し≥{x}ATR(H1)', v2 & (F.押しATR_H1 >= x)))
    rows.append(ev('v2・大きい調整中は見送り', v2 & ~F.大きい調整中))
    for x in (1.0, 1.5): rows.append(ev(f'v2・押し≥{x}・大きい調整中は見送り', v2 & (F.押しATR_H1 >= x) & ~F.大きい調整中))
    print(pd.DataFrame(rows).to_string(index=False))
    rows = [ev('v2', v2, ex) for ex in ('H4', 'H1@3', 'H1@5', 'H1@8', 'lock', 'ext@2', 'ext@3', 'ext@4', 'half')]
    print(pd.DataFrame(rows).to_string(index=False))
    F.to_pickle(f'{sym}_redo3.pkl')
