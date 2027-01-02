"""1/2 V1・V2・V5 の成績と DD（あなた「V1・V2 は定義化して結果まで、V5 は値段で、DD も見て決める。先の入りは保有中（B）。DD は一番高い所からの一番大きい下がりで良い」）。
4,693 件（11 通貨）。買いで書く（売りは逆）。
V1（TL）：H1 の押しの始まりから入りまでで、ヒゲ 0.6 ATR4 以上 かつ 線の向こうで閉じた M15 20 本以上 → 切る。
V2（水平線）：M15（0.3 ATR4 のジグザグ、H1 の押しの始まりから底まで）の、底・その前の山・その前の谷の 3 つが全部線の向こう → 切る。
V5：先の入りと同じ H4 の押し（起点が同じ）・同じ H4 の波の数で、先の入りをまだ持っている間（先の入り te < この入り te ≤ 先の決済 tend）、先の入りより悪い値段 → 切る。
成績：2R に届いた（スプ込み okc）＝ +2R、届かない ＝ −1R。DD：全通貨を決済の順に足した R の、一番高い所からの一番大きい下がり。連敗：決済の順で一番長い負けの続き。"""
import runpy, pickle, collections, io, contextlib
import numpy as np, pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L, h4n, yr = G['L'], G['h4n'], G['yr']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'
R = {(r['_s'], r['te'], r['v']): r for r in pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/R11.pkl', 'rb'))}
key = lambda e: (e['_s'], e['te'], e['v'])
def zz(h, l, z):
    P = []; d = 0; eh, el = h[0], l[0]; hi_i = lo_i = 0
    for k in range(1, len(h)):
        if d >= 0 and h[k] >= eh: eh, hi_i = h[k], k
        if d <= 0 and l[k] <= el: el, lo_i = l[k], k
        if d >= 0 and eh - l[k] >= z and hi_i < k or (d == 0 and eh - l[k] >= z): P.append((1, hi_i, eh)); d = -1; el, lo_i = l[k], k
        elif d <= 0 and h[k] - el >= z and lo_i < k or (d == 0 and h[k] - el >= z): P.append((-1, lo_i, el)); d = 1; eh, hi_i = h[k], k
    return P
V1, V2, V5 = set(), set(), set()
for s in sorted({e['_s'] for e in L}):
    M = pd.read_pickle(f'{SP}{s}_long_server.pkl').resample('15min').agg({'h': 'max', 'l': 'min'}).dropna()
    for e in [e for e in L if e['_s'] == s]:
        r = R.get(key(e)); nk = e.get('nk') or {}
        if not r or '_k' not in r: continue
        if r['_k'] == 'TL':
            if r['_w'] >= 0.6 and r['_n'] >= 20: V1.add(key(e))
            continue
        if nk.get('pn') is None or nk.get('pb') is None: continue
        v = e['v']; a4 = e['a4']; col = M.h.values if v > 0 else M.l.values; idx = None
        for o in (pd.Timedelta('-6h15min'), pd.Timedelta('-7h15min')):
            ix = M.index - o; j = ix.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s'))
            if j < len(col) and abs(col[j] - nk['pn']) < 1e-7: idx = ix; break
        if idx is None: continue
        MH = M.h.values if v > 0 else -M.l.values; ML = M.l.values if v > 0 else -M.h.values
        i0 = idx.searchsorted(pd.Timestamp(r['_ts'] * 60, unit='s')); i1 = idx.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'), 'right')
        if i1 - i0 <= 3: continue
        Z = zz(MH[i0:i1], ML[i0:i1], 0.3 * a4); lvv = v * e['lv']
        hs = [p for p in Z if p[0] == 1]; ls_ = [p for p in Z if p[0] == -1 and p[1] < (hs[-1][1] if hs else 0)]
        if hs and ls_ and v * nk['pb'] < lvv and hs[-1][2] < lvv and ls_[-1][2] < lvv: V2.add(key(e))
byh = collections.defaultdict(list)
for e in L: byh[(e['_s'], e['v'], ((e['lab'].get('H4') or {}).get('own') or {}).get('org'), h4n(e))].append(e)
for g, Y in byh.items():
    if g[2] is None: continue
    Y.sort(key=lambda e: e['te'])
    for i, b in enumerate(Y):
        for a in Y[:i]:
            if a['te'] < b['te'] <= a['tend'] and b['v'] * (b['px'] - a['px']) > 0: V5.add(key(b)); break
def st(X):
    X = sorted(X, key=lambda e: e['tend']); w = np.array([e['okc'] for e in X], bool); pl = np.where(w, 2.0, -1.0); cum = np.cumsum(pl)
    dd = float((np.maximum.accumulate(np.concatenate([[0], cum]))[1:] - cum).max()) if len(X) else 0
    ls = m = 0
    for x in w: m = 0 if x else m + 1; ls = max(ls, m)
    h1 = [e for e in X if yr(e['te']) <= 2014]; h2 = [e for e in X if yr(e['te']) > 2014]
    f = lambda Y: f"{100 * np.mean([e['okc'] for e in Y]):.0f}%" if Y else '-'
    return f"| {len(X):,} | {f(X)} | {f(h1)} / {f(h2)} | {pl.sum():+,.0f} | {dd:.0f} | {ls} |"
out = ['# V1・V2・V5 の成績と DD（1/2、4,693 件・11 通貨）', '', '2R に届いた＝+2R、届かない＝−1R。DD＝全通貨を決済の順に足した R の、一番高い所からの一番大きい下がり。前半＝2014 年まで、後半＝2015 年から。', '',
       '| 切り方 | 件数 | 勝率 | 前半 / 後半 | 合計 R | DD（R） | 最長連敗 |', '|---|---|---|---|---|---|---|']
ALL = L
for nm, S in [('今（切りなし）', set()), ('V1 だけ切る', V1), ('V2 だけ切る', V2), ('V5 だけ切る', V5), ('V1＋V2 切る', V1 | V2), ('V1＋V2＋V5 切る', V1 | V2 | V5)]:
    out.append(f"| {nm} " + st([e for e in ALL if key(e) not in S]))
out += ['', '**切った入りだけの成績**', '', '| 切った入り | 件数 | 勝率 | 前半 / 後半 | 合計 R | DD（R） | 最長連敗 |', '|---|---|---|---|---|---|---|']
for nm, S in [('V1', V1), ('V2', V2), ('V5', V5)]:
    out.append(f"| {nm} " + st([e for e in ALL if key(e) in S]))
out += ['', '**通貨ごとの V1＋V2＋V5 で切る数と、切った入りの勝率**', '', '| 通貨 | 件数 | 切る | 切った入りの勝率 | 残りの勝率 |', '|---|---|---|---|---|']
for s in sorted({e['_s'] for e in L}):
    X = [e for e in L if e['_s'] == s]; C = [e for e in X if key(e) in (V1 | V2 | V5)]; K = [e for e in X if key(e) not in (V1 | V2 | V5)]
    out.append(f"| {s} | {len(X)} | {len(C)} | {100 * np.mean([e['okc'] for e in C]):.0f}% | {100 * np.mean([e['okc'] for e in K]):.0f}% |" if C else f"| {s} | {len(X)} | 0 | - | - |")
open('results/rep4v125_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
