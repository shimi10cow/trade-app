# 12/30 あなた「H1 の押しの判定、クロスが起きた付近にちょうど押しが被っていた時、あまりカウントされていない気がする。見直したい」「20 件ぐらいチャート出していい、進めて」
#  h1ma.py の pba（クロス後の押しの回数）が数えていない形を探す（読むだけ）：
#   ① 押しの前の高値（ダウの点）がクロスより前で、押し安値はクロスの後 → 今は数えない（クロス後の高値がまだないので）
#   ② 押し安値がクロスの直前（H1 6 本以内）で、その前の安値より高い（切り上げ）・その前に高値があり、その後 H1 の終値がその高値を越えた → 今は数えない（クロスより前なので）
#  どちらも入る時点までに分かること（ダウの点は known が入りより前のもの）だけで見る。売りは逆。
import json, sys, os
os.environ.setdefault('WNAME', 'full20')
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/h1ma.py').read().split('out = {}')[0]; exec(src)
R = f'{ER}/results/' + os.environ.get('WNAME', 'full20'); MA = json.load(open(f'{R}/h1ma.json'))
A = json.load(open(f'{R}/all.json')); K = None if os.environ.get('PBXALL') else {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}   # 12/30 PBXALL=1: every entry (first on its bar), not only keep2a
E = [e for e in A if (K is None or (e['t0'], e['te'], e['v']) in K) and e['dup'] == 1 and e['ma'].get('x')]
N2 = int(os.environ.get('N2', '6'))
def find(e):
    v, te = e['v'], e['te']; k = HJ.searchsorted(te, 'right') - 1; d = v * (M20 - M75); c = k
    while c > 0 and d[c - 1] > 0: c -= 1
    bi = lambda r: int(HJ.searchsorted(r[2], 'right'))
    P = {}
    for r in P1[:PT.searchsorted(te, 'right')]: P[r[0]] = r
    pv = sorted(P.values(), key=lambda r: r[2]); out = {}
    # ①: the last pivot before c is a high (side v), and the next pivot (a low, side -v) is at/after c, confirmed (an H1 close past that high) by te
    before = [r for r in pv if bi(r) < c]; after = [r for r in pv if bi(r) >= c]
    if before and after and before[-1][1] == v and after[0][1] == -v:
        hi, lo = before[-1], after[0]; j = bi(lo); later = [i for i in range(j + 1, k + 1) if v * (Hc[i] - hi[3]) > 0]
        if later: out['c1'] = dict(hi=[hi[2], hi[3]], lo=[lo[2], lo[3]], tb=int(HJ[later[0]]))
    # ②: a low pivot within N2 H1 bars before c, higher than the low before it, with a high between them, and an H1 close past that high by te
    lows = [r for r in before if r[1] == -v]
    if lows and c - bi(lows[-1]) <= N2 and len(lows) >= 2 and v * (lows[-1][3] - lows[-2][3]) > 0:
        lo = lows[-1]; his = [r for r in before if r[1] == v and lows[-2][2] < r[2] < lo[2]]
        if his:
            hi = max(his, key=lambda r: v * r[3]); j = bi(lo); later = [i for i in range(j + 1, k + 1) if v * (Hc[i] - hi[3]) > 0]
            if later: out['c2'] = dict(hi=[hi[2], hi[3]], lo=[lo[2], lo[3]], tb=int(HJ[later[0]]), nb=int(c - bi(lo)))
    out['cx'] = int(HJ[c]); return out
res = {}; n1 = n2 = 0
for e in E:
    f = find(e); res[f"{e['t0']},{e['te']},{e['v']}"] = f; n1 += 'c1' in f; n2 += 'c2' in f
json.dump(res, open(f'{R}/h1pbx.json', 'w')); print('クロス後の入り', len(E), '①', n1, '②', n2, '両方', sum('c1' in f and 'c2' in f for f in res.values()))
