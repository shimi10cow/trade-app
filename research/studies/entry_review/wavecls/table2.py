# 12/26: step ② — D1 × H4 (coarse boxes), only boxes with 30+ trades
import json, os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', 'cls_labels.json')))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
def c(s, tf):
    if not s: return 'なし'
    if s['ph'] == '押し': return '押し2' if s['n'] == 2 else '押し4〜6' if s['n'] <= 6 else '押し8+'
    return '推進1' if s['n'] == 1 else '推進3+'
B = {}
for e in L: B.setdefault((c(e['lab']['D1']['own'], 'D1'), c(e['lab']['H4']['own'], 'H4')), []).append(e)
r = lambda x, Y: sum(1 for e in Y if e['mfe'] >= x) / len(Y) if Y else float('nan')
print("| 日足 | 4H | 件数 | 1R | 2R | 3R | 2R 偶数年 | 2R 奇数年 |\n|---|---|---|---|---|---|---|---|")
for k in sorted(B, key=lambda k: -len(B[k])):
    X = B[k]
    if len(X) < 30: continue
    ev = [e for e in X if yr(e['te']) % 2 == 0]; od = [e for e in X if yr(e['te']) % 2]
    print(f"| {k[0]} | {k[1]} | {len(X)} | {r(1,X):.0%} | {r(2,X):.0%} | {r(3,X):.0%} | {r(2,ev):.0%}（{len(ev)}） | {r(2,od):.0%}（{len(od)}） |")
print('30 件未満の箱', sum(1 for k in B if len(B[k]) < 30), '個・', sum(len(B[k]) for k in B if len(B[k]) < 30), '件')
