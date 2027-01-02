"""1/2 あなた「ダウ転換は、買いなら M15 が高値を切り下げている（高値が少なくとも 2 点ある）状態で、その 1 つを抜いてくること。高値が 1 個しかなかったら、ダウ転換ではなくただの切り上げ（高値更新）。それを分けて見たい」:
今の条件（4,693 件）のダウ転換の入り（trig にダウ転換、nk.k=dow）を、ネック（抜いた高値）の前の M15 の高値で 3 つに分ける（買いで書く、売りは逆）：
 ① 高値の切り下げを抜いた：ネックの前（触れる 24 時間前から）に M15 の高値があり、その一番近い高値がネックより高い（＝高値 2 点以上で切り下げ）。
 ② 前の高値がネック以下：ネックの前に高値はあるが、ネックより低い（切り下げになっていない）。
 ③ 高値がネック 1 つだけ：ネックの前に M15 の高値がない。
M15 の高値・安値は cand_v7 の zigzag と同じ（0.3 ATR4 戻ったら決まる）。時間は通貨ごとにネックの値段で合わせた。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, collections, json
import pandas as pd, numpy as np
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4re7.py')
L, h4n, c, COL, WS, ks, HZK = G['L'], G['h4n'], G['c'], G['G']['COL'], G['WS'], G['ks'], G['HZK']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'
D = [e for e in L if 'ダウ転換' in e['trig'] and (e.get('nk') or {}).get('k') == 'dow']
def zig(h, l, zz):
    P = []; d = 0; eh, el = h[0], l[0]; hi_i = lo_i = 0
    for k in range(1, len(h)):
        if d >= 0 and h[k] >= eh: eh, hi_i = h[k], k
        if d <= 0 and l[k] <= el: el, lo_i = l[k], k
        if d >= 0 and eh - l[k] >= zz and hi_i < k or (d == 0 and eh - l[k] >= zz): P.append((1, hi_i, eh)); d = -1; el, lo_i = l[k], k
        elif d <= 0 and h[k] - el >= zz and lo_i < k or (d == 0 and h[k] - el >= zz): P.append((-1, lo_i, el)); d = 1; eh, hi_i = h[k], k
    return P
CAT = {}; NOMATCH = 0; ZNF = [0]; PREV = {}; ZZ = {}; MV = {}
for s in sorted({e['_s'] for e in D}):
    d = pd.read_pickle(f'{SP}{s}_long_server.pkl'); m = d.resample('15min').agg({'h': 'max', 'l': 'min'}).dropna()
    X = [e for e in D if e['_s'] == s]
    off = collections.Counter()
    for e in X[:40]:
        nk = e['nk']; t = pd.Timestamp(nk['tn'] * 60, unit='s'); col = 'h' if e['v'] > 0 else 'l'
        w = m.loc[t - pd.Timedelta(hours=14):t + pd.Timedelta(hours=14)]
        for x in w.index[(w[col] - nk['pn']).abs() < 1e-7]: off[x - t] += 1
    OS = [o for o, _ in off.most_common(3)]; print(s, off.most_common(3))
    H, Lw = m.h.values, m.l.values
    for e in X:
        nk = e['nk']; v = e['v']; col = H if v > 0 else Lw; colb = Lw if v > 0 else H; idx = None
        for o in OS:   # 1/2: ネックと底の値段が合う時間のずれを入りごとに選ぶ（夏時間で 1 時間ずれる）
            ix = m.index - o; j = ix.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s')); jb = ix.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'))
            if j < len(col) and jb < len(colb) and abs(col[j] - nk['pn']) < 1e-7 and abs(colb[jb] - nk['pb']) < 1e-7: idx = ix; break
        if idx is None: CAT[id(e)] = None; NOMATCH += 1; continue
        a = idx.searchsorted(pd.Timestamp((e['t0'] - 24 * 60) * 60, unit='s')); b = idx.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'), 'right')
        tn = idx.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s'))
        if b - a < 3: CAT[id(e)] = '③'; continue
        hh, ll = (H[a:b], Lw[a:b]) if v > 0 else (-Lw[a:b], -H[a:b])
        ZA = zig(hh, ll, 0.3 * e['a4']); P = [p for p in ZA if p[0] == 1]
        ZZ[id(e)] = (tn, [(p[0], a + p[1], p[2]) for p in ZA])   # 1/2 V4: M15 の山と谷（買いの向きにそろえた値）
        i0 = idx.searchsorted(pd.Timestamp(e['t0'] * 60, unit='s'))
        for hrs in (8, 24):   # 1/2 V3: 触れるまでの動きの強さ（買いなら、触れる前 hrs 時間の一番高い所から底まで、ATR4）
            j0 = idx.searchsorted(pd.Timestamp((e['t0'] - hrs * 60) * 60, unit='s'))
            MV[(id(e), hrs)] = float((max(hh[:max(1, i0 - a + 1)].max() if i0 > a else hh[0], (H[j0:i0 + 1] if v > 0 else -Lw[j0:i0 + 1]).max()) - v * nk['pb']) / e['a4'])
        if not any(abs(a + p[1] - tn) <= 1 for p in P): ZNF[0] += 1
        prev = [p for p in P if a + p[1] < tn - 1]
        pn = v * nk['pn']
        CAT[id(e)] = '③' if not prev else ('①' if prev[-1][2] > pn + 1e-9 else '②')
        if prev: PREV[id(e)] = (int(idx[a + prev[-1][1]].value // 60_000_000_000), float(v * prev[-1][2]))
print('時間が合わない', NOMATCH, 'ネックが zigzag の高値にない', ZNF[0], '/', len(D))
NM = {'①': '① 高値の切り下げを抜いた（高値 2 点以上）', '②': '② 前の高値がネック以下（切り下げていない）', '③': '③ 高値がネック 1 つだけ'}
cat = lambda e: CAT.get(id(e))
out = ['# ダウ転換の入りを、ネックの前の M15 の高値で分ける（今の条件の後、11 通貨、1/2）', '', f'ダウ転換の入り {len(D)} 件 {c(D)}（時間が合わず分けられない {NOMATCH} 件）。セル＝スプ込み 2R（件数）前半/後半。', '',
       '## 1. × H4 の波', '', '| 分け | H4 押し 2 波 | 4 波 | 6 波 | 8 波 | まとめ | 割合 |', '|---|---|---|---|---|---|---|']
for k in NM:
    X = [e for e in D if cat(e) == k]; out.append(f'| {NM[k]} | ' + ' | '.join(c([e for e in X if h4n(e) == w]) for w in WS) + f' | {c(X)} | {100 * len(X) / len(D):.0f}% |')
out += ['', '## 2. × M15 の調整 TL（頭）', '', '| 分け | 頭なし | TL抜け→ | TL未抜け→ |', '|---|---|---|---|']
for k in NM:
    out.append(f'| {NM[k]} | ' + ' | '.join(c([e for e in D if cat(e) == k and f(e)]) for f in (lambda e: 'TL' not in e['trig'], lambda e: 'TL抜け' in e['trig'], lambda e: 'TL未抜け' in e['trig'])) + ' |')
out += ['', '## 3. × 根拠', '', '| 分け | TL だけ | 水平線あり |', '|---|---|---|']
for k in NM: out.append(f'| {NM[k]} | {c([e for e in D if cat(e) == k and not (ks(e) & HZK)])} | {c([e for e in D if cat(e) == k and (ks(e) & HZK)])} |')
out += ['', '## 4. × 日足の塊', '', '| 分け | ' + ' | '.join(t for t, _ in COL) + ' |', '|---' * (len(COL) + 1) + '|']
for k in NM: out.append(f'| {NM[k]} | ' + ' | '.join(c([e for e in D if cat(e) == k and f(e)]) for _, f in COL) + ' |')
open('results/rep4dow_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
