"""Rule search on the 20-year candidate table: conjunctions of up to 3 conditions (per TF).
Choose on: area precision (2021-12..) and avg R in the three older periods (03-07, 08-12, 13-18); 19-26 R is the check (not used to choose).
Run in long20.  python3 search.py EURUSD"""
import sys, itertools, numpy as np, pandas as pd
E = pd.read_pickle('EURUSD_cand.pkl'); E = E[E.R.notna()].reset_index(drop=True)
NUM = ['日足MA差', '日足MA20との位置', 'H4MA差', 'H4MA20との位置', 'H4MA75との位置', 'H1MA差', 'H1MA75との位置', '推進の大きさ_H4ATR', '押しの深さ', '押しの長さ_時間', 'H4ストキャス', 'H4レンジ内位置', '日足_伸び', '損切りpips']
C = {}
for f in NUM:
    v = E[f]; q1, q2 = v.quantile([1 / 3, 2 / 3])
    C[f'{f}≤{q1:.2g}'] = (v <= q1).values; C[f'{f}{q1:.2g}〜{q2:.2g}'] = ((v > q1) & (v <= q2)).values; C[f'{f}>{q2:.2g}'] = (v > q2).values
    C[f'{f}>{q1:.2g}'] = (v > q1).values; C[f'{f}≤{q2:.2g}'] = (v <= q2).values
for f in ['日足ダウ', 'H4ダウ', 'H1ダウ']:
    C[f'{f}=順'] = (E[f] > 0).values; C[f'{f}≠逆'] = (E[f] >= 0).values
for f in ['押しがH4MA20に届いた', '押しがH4MA75に届いた', '押しで推進TLタッチ', '押しでH4水平線タッチ']:
    C[f] = (E[f] > 0).values; C[f'not {f}'] = (E[f] <= 0).values
C['TL割れ後でない'] = (E['TL割れ後'] <= 0).values
names = list(C); M = np.array([C[k] for k in names])
R = E.R.values; ok = E.ok.values; win = E.in_win.values; P = E.期.astype(str).values; yrs = {'03-07': 4.6, '08-12': 5, '13-18': 6, '19-26': 8}
def score(mask):
    o = {}
    for p in ('03-07', '08-12', '13-18', '19-26'):
        mm = mask & (P == p); o[p] = (mm.sum(), R[mm].mean() if mm.sum() else np.nan)
    w = mask & win; return o, (ok[w].mean() if w.sum() else np.nan), w.sum()
rows = []
for tf in ('H1', 'M15'):
    base = (E.tf == tf).values
    idx = range(len(names))
    for k in (1, 2, 3):
        for comb in itertools.combinations(idx, k):
            if len({names[i].split('≤')[0].split('>')[0].split('〜')[0].replace('not ', '').split('=')[0].split('≠')[0] for i in comb}) < k: continue
            mask = base & M[list(comb)].all(axis=0)
            if mask.sum() < 60: continue
            o, prec, nw = score(mask)
            dev = [o[p][1] for p in ('03-07', '08-12', '13-18')]; nd = [o[p][0] for p in ('03-07', '08-12', '13-18')]
            if min(nd) < 12 or nw < 12: continue
            rows.append(dict(tf=tf, rule=' & '.join(names[i] for i in comb), k=k, 回数_年=round(mask.sum() / 23.6, 1), 的中率=round(prec * 100),
                             R0307=round(dev[0], 2), R0812=round(dev[1], 2), R1318=round(dev[2], 2), 最低R_古い3期=round(min(dev), 2), R1926=round(o['19-26'][1], 2), n1926=o['19-26'][0]))
S = pd.DataFrame(rows); S.to_pickle('EURUSD_search.pkl')
pd.set_option('display.width', 300); pd.set_option('display.max_colwidth', 110)
print('rules tried', len(S))
G = S[(S.最低R_古い3期 > 0.15) & (S.的中率 >= 35)].sort_values(['的中率', '最低R_古い3期'], ascending=False)
print('pass (old 3 periods all > +0.15R & precision >= 35%):', len(G), ' of which 19-26 > 0:', int((G.R1926 > 0).sum()))
print(G.head(40).to_string(index=False))
# sanity: how many would pass by chance? shuffle R within period
rng = np.random.default_rng(0); Rs = R.copy()
for p in np.unique(P): ix = np.flatnonzero(P == p); Rs[ix] = rng.permutation(R[ix])
