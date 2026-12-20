"""Wider rule search (20 years, both area windows).  Conditions: tercile bins of every numeric feature (incl. daily regime) + flags; up to 3 per rule, per TF.
R = stop corr. low - 1 ATR(H1), exit v3.1 (column R);  R2 = stop corr. low - 1 ATR(H4), H4 trail (computed here).
Run in long20.  python3 search2.py -> EURUSD_search2.pkl"""
import sys, io, contextlib, itertools; sys.path.insert(0, '.'); sys.argv = ['x', 'EURUSD']
import numpy as np, pandas as pd
import mgmt as MG
E = MG.E.reset_index(drop=True)
if 'R2' not in E:
    R2 = []
    for r in E.itertuples():
        en = MG.WS.SD[r.s][2][r.t] + MG.SPR; sl = r.low - MG.A4[r.t]
        R2.append(MG.sim(r.s, r.t, en, sl, 'H4') if en - sl > 0 else np.nan)
    E['R2'] = R2; E.to_pickle('EURUSD_cand3.pkl')
NUM = ['日足MA差', '日足MA20との位置', 'H4MA差', 'H4MA20との位置', 'H4MA75との位置', 'H1MA差', 'H1MA75との位置', '推進の大きさ_H4ATR', '押しの深さ', '押しの長さ_時間',
       'H4ストキャス', 'H4レンジ内位置', '日足_伸び', '損切りpips', 'D1_ADX', 'D1_幅60', 'D1_傾き', 'D1_位置60', 'D1_DI差']
C = {}
for f in NUM:
    v = E[f]; q1, q2 = v.quantile([1 / 3, 2 / 3])
    C[(f, f'≤{q1:.2g}')] = (v <= q1).values; C[(f, f'{q1:.2g}〜{q2:.2g}')] = ((v > q1) & (v <= q2)).values; C[(f, f'>{q2:.2g}')] = (v > q2).values
    C[(f, f'>{q1:.2g}')] = (v > q1).values; C[(f, f'≤{q2:.2g}')] = (v <= q2).values
for f in ['日足ダウ', 'H4ダウ', 'H1ダウ']: C[(f, '=順')] = (E[f] > 0).values; C[(f, '≠逆')] = (E[f] >= 0).values
for f in ['押しがH4MA20に届いた', '押しがH4MA75に届いた', '押しで推進TLタッチ', '押しでH4水平線タッチ']: C[(f, 'あり')] = (E[f] > 0).values; C[(f, 'なし')] = (E[f] <= 0).values
C[('TL割れ後', 'でない')] = (E['TL割れ後'] <= 0).values
keys = list(C); M = np.array([C[k] for k in keys]); feat = [k[0] for k in keys]
R = E.R.values; R2 = E.R2.values; P = E.期.astype(str).values; wn, on, wo, oo = E.win_new.values, E.ok_new.values, E.win_old.values, E.ok_old.values
PS = [P == p for p in ('03-07', '08-12', '13-18', '19-26')]
rows = []
for tf in ('H1', 'M15'):
    base = (E.tf == tf).values
    for k in (1, 2, 3):
        for comb in itertools.combinations(range(len(keys)), k):
            if len({feat[i] for i in comb}) < k: continue
            mask = base & M[list(comb)].all(axis=0)
            ns = mask.sum()
            if ns < 50: continue
            nper = [(mask & p).sum() for p in PS]
            if min(nper[:3]) < 10: continue
            mn = mask & wn
            if mn.sum() < 10: continue
            r1 = [R[mask & p].mean() for p in PS]; r2 = [np.nanmean(R2[mask & p]) for p in PS]; mo = mask & wo
            rows.append((tf, ' & '.join(f'{keys[i][0]}{keys[i][1]}' for i in comb), k, round(ns / 23.6, 1), round(on[mn].mean() * 100), round(oo[mo].mean() * 100) if mo.sum() else np.nan, int(mo.sum()),
                         *[round(v, 2) for v in r1], *[round(v, 2) for v in r2]))
S = pd.DataFrame(rows, columns=['tf', 'rule', 'k', '回数_年', '的中new', '的中old', 'n_old', 'R0307', 'R0812', 'R1318', 'R1926', 'Rb0307', 'Rb0812', 'Rb1318', 'Rb1926'])
S.to_pickle('EURUSD_search2.pkl'); print('rules', len(S))
