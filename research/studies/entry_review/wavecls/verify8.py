# 12/29 (user: 「条件分岐がすごく複雑になってるから、ちゃんと検証で回せるようになってるか改めて確認してほしい」): an independent re-check of every entry of a run
#  (LINESW=1 [+BOTRESET=1]) from the raw M15 bars: the zigzag, the bottom, the 出入口／ネック, the double-bottom rules, the first close beyond, the 失敗 rule and the stop
#  are recomputed here with code written apart from trig8 (only the bar arrays and settings come from cand_v7). DIR = run folder with wide_<y>.json and wide_<y>_diag.json.
import os, sys, json, collections, numpy as np
src = open('cand_v7.py').read(); cut = src.index('for name,a,b in WIN: E_+=episodes'); exec(src[:cut])
DIR = os.environ['DIR']; YS = [int(y) for y in os.environ.get('YS', '2010,2013,2017,2023').split(',')]; BR = int(os.environ.get('BOTRESET', '0'))
C = MJ; H_, L_, C_ = Mh, Ml, Mc
pc = np.r_[C_[0], C_[:-1]]; tr = np.maximum(H_ - L_, np.maximum(abs(H_ - pc), abs(L_ - pc))); A7 = np.empty_like(tr); A7[0] = tr[0]
for k in range(1, len(tr)): A7[k] = A7[k - 1] + (tr[k] - A7[k - 1]) / 7
def zz(a, b, size):   # my own swing points: a high is fixed once price falls `size` from it (bars a..b-1 only); size(k) per bar
    P = []; d = 0; hi, hk, lo, lk = H_[a], a, L_[a], a
    for k in range(a + 1, b):
        s = size(k)
        if d >= 0 and H_[k] >= hi: hi, hk = H_[k], k
        if d <= 0 and L_[k] <= lo: lo, lk = L_[k], k
        if (d >= 0 and hi - L_[k] >= s and hk < k) or (d == 0 and hi - L_[k] >= s): P.append((1, hk, hi)); d = -1; lo, lk = L_[k], k
        elif (d <= 0 and H_[k] - lo >= s and lk < k) or (d == 0 and H_[k] - lo >= s): P.append((-1, lk, lo)); d = 1; hi, hk = H_[k], k
    return P
def judge(v, t0, lv, a4, tl, i):   # what the rule says at bar i: None or (kind, neck index, neck price, bottom index, bottom price, first-bottom)
    a = max(0, C.searchsorted(t0 - 24 * 60)); i0 = C.searchsorted(t0, 'left'); X = L_ if v > 0 else H_
    size = (lambda k: ZZ * a4) if tl else (lambda k: 2.2 * A7[k])
    P = zz(a, i, size); mg = 0.1 * a4; near = lambda x: -1.0 * a4 <= v * (x - lv) <= TOUCHTOL * a4
    ext = lambda s, e: s + int(np.argmin(X[s:e]) if v > 0 else np.argmax(X[s:e]))
    beyond = lambda L, s: not (v * (C_[s:i] - L) > mg).any() and v * (C_[i] - L) > mg
    out = []
    hs = [p for p in P if p[0] == v]
    if hs:   # double bottom: last fixed high = neck, the low after it, the fixed low before it
        m, Ln = hs[-1][1], hs[-1][2]
        if m + 1 < i:
            bi = ext(m + 1, i); b = X[bi]; pl = [p for p in P if p[0] == -v and p[1] < m]
            if pl and abs(pl[-1][2] - b) <= 0.3 * a4 and near(b) and near(pl[-1][2]) and v * (Ln - pl[-1][2]) >= DBP_ * a4 and v * (Ln - b) >= PROM * a4 and beyond(Ln, m + 1):
                out.append(('db', m, Ln, bi, b, pl[-1][1]))
    if tl and BR: li = ext(max(a, i0 - 3), i) if i > max(a, i0 - 3) else ext(a, i)
    elif tl: li = ext(a, i)
    else: li = ext(hs[-1][1] + 1, i) if hs and hs[-1][1] + 1 < i else ext(a, i)
    lo = X[li]; Hb = [p for p in P if p[0] == v and p[1] < li]
    if tl and BR: Hb = [p for p in Hb if v * (p[2] - lo) >= PROM * a4]
    if near(lo) and Hb and v * (Hb[-1][2] - lo) >= PROM * a4 and beyond(Hb[-1][2], li + 1): out.append(('dow', Hb[-1][1], Hb[-1][2], li, lo, None))
    return out[0] if out else None
res = collections.Counter(); bad = []
for y in YS:
    E = json.load(open(f'{DIR}/wide_{y}.json')); LG = {(r['v'], r['t0']): r for r in json.load(open(f'{DIR}/wide_{y}_diag.json'))['log']}
    for e in E:
        v, t0, a4 = e['v'], e['t0'], e['a4']; nk = e['nk']; lv = nk['lv']; lg = LG.get((v, t0), {})
        tl = any('TL' in z for z in (e.get('hk') or lg.get('line') or e['line']).split('・')); res['線の種類（触れた時）と最後の根拠の TL かどうかが同じ'] += tl == any('TL' in z for z in e['line'].split('・'))
        i0 = C.searchsorted(t0, 'left'); ie = C.searchsorted(e['te']); X = L_ if v > 0 else H_
        first = None
        for i in range(i0, ie + 1):
            if v * (X[i] - lv) < -1.0 * a4: first = ('失敗', i); break
            if i - max(0, C.searchsorted(t0 - 24 * 60)) < 2: continue
            j = judge(v, t0, lv, a4, tl, i)
            if j: first = (j, i); break
        ok = first is not None and first[0] != '失敗' and first[1] == ie
        res['入る足が同じ（最初に条件を満たす足）'] += ok
        if ok:
            j = first[0]; res['形が同じ（ダブル／ダウ転換）'] += (j[0] == nk['k'])
            res['ネック・出入口の足と値段が同じ'] += (int(C[j[1]]) == nk['tn'] and abs(j[2] - nk['pn']) < 1e-9)
            res['底の足と値段が同じ'] += (int(C[j[3]]) == nk['tb'] and abs(j[4] - nk['pb']) < 1e-9)
            res['損切り＝底の 0.1 ATR4 向こう'] += abs(e['sl'] - (nk['pb'] - v * 0.1 * e['a4'])) < 1e-6
            res['入る値段＝入る足の終値'] += abs(e['px'] - C_[ie]) < 1e-9
        else: bad.append(dict(v=v, t0=t0, te=e['te'], kind=nk['k'], tl=tl, mine=(first[0] if first and first[0] == '失敗' else (first[0][0], int(C[first[1]])) if first else None)))
        res['件数'] += 1
n = res['件数']; print(DIR, 'BOTRESET', BR)
for k, c in res.items(): print(f'  {k}: {c}/{n}')
json.dump(bad, open(f'{DIR}/verify_bad.json', 'w'), default=str); print('  違った', len(bad), bad[:5])
