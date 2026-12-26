# 12/26 (user: 「n波の中」で分ける、推進波 1・3・5・7・9 以上で見る): box = the wave the entry sat in on that TF, as known at entry.
# Even n = inside pullback n (aims at n+1), odd n = inside impulse n (a smaller dip). Rows grouped by impulse: 1 / 2・3 / 4・5 / 6・7 / 8+・9+.
# Then the step-down split (agreed 12/26: 4 TFs, different coarseness): H4 row → D1 (1・2 / 3・4 / 5+) → W1 (same / opposite / none)
# → H1 (odd = impulse / even = pullback); a split is kept only while each side has 30+ trades. Stop only (mfe), even / odd years.
import json, os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', 'cls_labels.json')))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
def wn(s):  # wave number the entry sits in
    if not s: return None
    return s['n']
def name(n):
    if n is None: return '目線なし'
    return '8波以上の中' if n >= 8 and n % 2 == 0 else '9波以上の中' if n >= 9 else f'{n}波の中'
ORD = ['1波の中', '2波の中', '3波の中', '4波の中', '5波の中', '6波の中', '7波の中', '8波以上の中', '9波以上の中', '目線なし']
GRP = {'1波の中': '1波', '2波の中': '3波', '3波の中': '3波', '4波の中': '5波', '5波の中': '5波', '6波の中': '7波', '7波の中': '7波', '8波以上の中': '9波以上', '9波以上の中': '9波以上', '目線なし': '—'}
r = lambda x, Y: sum(1 for e in Y if e['mfe'] >= x) / len(Y) if Y else float('nan')
def cells(X):
    ev = [e for e in X if yr(e['te']) % 2 == 0]; od = [e for e in X if yr(e['te']) % 2]
    f = lambda Y: f"{r(2,Y):.0%}（{len(Y)}）" if Y else '—'
    return f"{len(X)}{'' if len(X) >= 30 else '（参考）'} | {r(1,X):.0%} | {r(2,X):.0%} | {r(3,X):.0%} | {sorted(e['mfe'] for e in X)[len(X)//2]:.1f} | {f(ev)} | {f(od)}"
HDR = "| 件数 | 1R | 2R | 3R | 伸び中央 | 2R 偶数年 | 2R 奇数年 |"
print(f"全部 {len(L)} 件：{cells(L)}\nでたらめの目安：1R 50%・2R 33%・3R 25%")
for tf in ('W1', 'D1', 'H4', 'H1'):
    print(f"\n### {tf}\n| 推進波 | 入った所 {HDR}\n|---|---|---|---|---|---|---|---|---|")
    B = {}
    for e in L: B.setdefault(name(wn(e['lab'][tf]['own'])), []).append(e)
    for k in ORD:
        if k in B: print(f"| {GRP[k]} | {k} | {cells(B[k])} |")
# step-down split from H4
def d1c(s):
    n = wn(s); return '日足なし' if n is None else '日足 1・2波' if n <= 2 else '日足 3・4波' if n <= 4 else '日足 5波以上'
def w1c(e):
    x = e['lab']['W1']; o, p = x['own'], x['opp']
    if not o and not p: return '週足なし'
    if o and (not p or (o['org'] or 0) >= (p['org'] or 0)): return '週足 同じ向き'
    return '週足 逆'
def h1c(s):
    n = wn(s); return '1時間 なし' if n is None else '1時間 推進の中' if n % 2 else '1時間 押しの中'
STEPS = [('日足', lambda e: d1c(e['lab']['D1']['own'])), ('週足', w1c), ('1時間', lambda e: h1c(e['lab']['H1']['own']))]
print(f"\n### 4H から順に分ける（分けた後どちらも 30 件以上ある時だけ分ける）\n| 箱 {HDR}\n|---|---|---|---|---|---|---|---|")
def split(path, X, k):
    print(f"| {' ＞ '.join(path)} | {cells(X)} |")
    for j in range(k, len(STEPS)):
        S = {}
        for e in X: S.setdefault(STEPS[j][1](e), []).append(e)
        big = {a: b for a, b in S.items() if len(b) >= 30}
        if len(big) >= 2:
            for a in sorted(big): split(path + [a], big[a], j + 1)
            return
B = {}
for e in L: B.setdefault(name(wn(e['lab']['H4']['own'])), []).append(e)
for k in ORD:
    if k in B and len(B[k]) >= 30: split(['4H ' + k], B[k], 0)
