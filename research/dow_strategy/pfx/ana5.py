import pandas as pd, numpy as np, glob
A = []
for tag, per in (('tp', '直近5'), ('told', '前5'), ('tanc', '前10')):
    for f in glob.glob(f'{tag}X_*.pkl'):
        d = pd.read_pickle(f); d['per'] = per; A.append(d)
A = pd.concat(A, ignore_index=True); A['anyln'] = A[['fort', 'gate', 'h4sw', 'd1sw']].any(axis=1)
EX = ['R', 'R_H4', 'R_H4_H1@3', 'R_H1', 'R_H1_M15@5', 'R_M15']
EN = {'そのまま': lambda d: d.R == d.R, '日足75上向き': lambda d: d.d75slope == 1, '線で反発': lambda d: d.anyln, 'H4山谷': lambda d: d.h4sw,
      'D点数>=2': lambda d: d.dscore >= 2, '日足推進線': lambda d: d.impd == True, 'H4ダウ同': lambda d: d.h4maj == 1, 'H4ダウ逆': lambda d: d.h4maj == 0,
      'H1ダウ同': lambda d: d.h1maj == 1, 'H4傾き>=.35': lambda d: d.sl4 >= .35}
def tm(x):
    k = max(1, int(len(x) * .05)); return x.sort_values().iloc[:-k].mean()
print('== 9通貨合計：決済ごとの平均R（直近5 / 前5 / 前10）、上位5%除く ==')
for e in EX:
    print(f'{e:12s}', ' | '.join(f"{A[A.per==p][e].mean():+.2f} 削{tm(A[A.per==p][e]):+.2f}" for p in ('直近5', '前5', '前10')))
print()
# per pair: combos passing all 3 periods (mean>0 and trimmed>0, n>=8 each)
hits = []
for s in sorted(A.sym.unique()):
    for en, f in EN.items():
        for e in EX:
            ok = True; cells = []
            for p in ('直近5', '前5', '前10'):
                d = A[(A.sym == s) & (A.per == p)]; d = d[f(d)][e]
                if len(d) < 8 or d.mean() <= 0 or tm(d) <= 0: ok = False
                cells.append(f"{d.mean():+.2f}/{tm(d):+.2f}({len(d)})" if len(d) else '-')
            if ok: hits.append((s, en, e, *cells))
print('== 3期間すべてで 平均>0 かつ 上位5%除く>0 ==')
for h in hits: print(*h)
print(len(hits), '/', len(A.sym.unique()) * len(EN) * len(EX))
