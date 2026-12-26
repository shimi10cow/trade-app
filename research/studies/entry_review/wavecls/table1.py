# 12/26: step ① — one TF at a time. Box = the trade's own view as known at entry. Stop only (mfe = furthest R before the stop).
import json, os, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', 'cls_labels.json')))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
def box(s):
    if not s: return '目線なし'
    n = s['n']
    if s['ph'] == '押し': return f"押し{n if n <= 6 else '8+' if n >= 8 else n}（{'次' if n<=6 else ''}{n+1 if n<=6 else ''}を狙う）".replace('（を狙う）','')
    return f"推進{n if n <= 7 else '9+'}の途中"
def row(name, X):
    if not X: return None
    r = lambda x, Y: sum(1 for e in Y if e['mfe'] >= x) / len(Y) if Y else float('nan')
    ev = [e for e in X if yr(e['te']) % 2 == 0]; od = [e for e in X if yr(e['te']) % 2]
    return f"| {name} | {len(X)} | {r(1,X):.0%} | {r(2,X):.0%} | {r(3,X):.0%} | {sorted(e['mfe'] for e in X)[len(X)//2]:.1f} | {r(2,ev):.0%}（{len(ev)}） | {r(2,od):.0%}（{len(od)}） |"
print(f"全部 {len(L)} 件。でたらめの目安：1R 50%・2R 33%・3R 25%")
for tf in ('W1', 'D1', 'H4', 'H1'):
    print(f"\n### {tf}（自分の目線）\n| 箱 | 件数 | 1R | 2R | 3R | 伸び中央 | 2R 偶数年 | 2R 奇数年 |\n|---|---|---|---|---|---|---|---|")
    B = {}
    for e in L: B.setdefault(box(e['lab'][tf]['own']), []).append(e)
    key = lambda k: (k.startswith('目線'), k.startswith('推進'), int(''.join(c for c in k[2:4] if c.isdigit()) or 99))
    for k in sorted(B, key=key): print(row(k, B[k]))
print(row('全部', L))
