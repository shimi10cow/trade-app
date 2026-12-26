# 12/26 (user: 根拠をどれを選べばいいか): 根拠 (from the candidate's touched lines) × H1 position at entry. Stop only, even / odd years.
import json, pandas as pd, os
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', 'cls_labels.json'))); yr = lambda t: pd.Timestamp(t * 60, unit='s').year
r = lambda Y: sum(e['mfe'] >= 2 for e in Y) / len(Y) if Y else float('nan')
h = lambda e, tf: (e['lab'][tf]['own'] or {}).get('n')
def g(e):
    P = e['line'].split('・'); tl = [p for p in P if '推進TL' in p]; hz = [p for p in P if '推進TL' not in p]
    if hz and tl: return '水平線＋推進TL'
    if hz: return '水平線だけ'
    if any('H4' in p or 'D1' in p for p in tl): return '4H・日足の推進TL'
    return '1時間の推進TL だけ'
def env(e):
    a = h(e, 'H1'); return '1時間 1・2波の中' if a and a <= 2 else '1時間 3波以上の中' if a else '1時間なし'
B = {}
for e in L: B.setdefault((g(e), env(e)), []).append(e)
print('| 根拠 | 1時間 | 件数 | 2R | 偶数年 | 奇数年 |\n|---|---|---|---|---|---|')
for k in sorted(B):
    X = B[k]; ev = [e for e in X if yr(e['te']) % 2 == 0]; od = [e for e in X if yr(e['te']) % 2]
    print(f"| {k[0]} | {k[1]} | {len(X)} | {r(X):.0%} | {r(ev):.0%}（{len(ev)}） | {r(od):.0%}（{len(od)}） |")
