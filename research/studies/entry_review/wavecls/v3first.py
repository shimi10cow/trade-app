"""1/2 V3（6 回目の案）。あなた「急落（売りは急騰）の後の最初の M15 の転換では入りたくない（急落の中の押しを使ったダウ転換も、直後のダブルボトムも）。
一度戻ってからまた線まで来て、もう一回転換した 2 回目からは入っていい」。
急落：v3sel6 と同じ（押しの始まり＝線に向かってきた H1 のトレンドの始まり、その中に 4 時間で 2 ATR4 以上）。買いで書く。
最初の転換：急落の安値の足から、M15 の終値が『その時までに確定した一番新しい M15 の山』（入りと同じ 0.3 ATR4 のジグザグ、急落の始まりから数える）を初めて越えた足。
入りがその足（前後 1 本）か、それより前 → 切る。それより後（2 回目から）→ 残す。読むだけ。"""
import runpy, pickle
import numpy as np, pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L = G['L']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'; PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
O = pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3e.pkl', 'rb'))
key = lambda e: (e['_s'], e['te'], e['v'])
tm = lambda ix: np.asarray((ix - pd.Timestamp(0)) // pd.Timedelta('1min'), dtype=np.int64)
OUT = {}
for s in PG:
    M = pd.read_pickle(f'{SP}{s}_long_server.pkl').resample('15min').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    for e in [e for e in L if e['_s'] == s and key(e) in O]:
        o = O[key(e)]; nk = e['nk']; v = e['v']; a4 = e['a4']; col = M.h.values if v > 0 else M.l.values; idx = None
        for of in (pd.Timedelta('-6h15min'), pd.Timedelta('-7h15min')):
            ix = M.index - of; j = ix.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s'))
            if j < len(col) and abs(col[j] - nk['pn']) < 1e-7: idx = ix; break
        if idx is None: continue
        H = M.h.values if v > 0 else -M.l.values; Lo = M.l.values if v > 0 else -M.h.values; C = M.c.values * v
        icl = idx.searchsorted(pd.Timestamp(o['clt'] * 60, unit='s')); ie = idx.searchsorted(pd.Timestamp(e['te'] * 60, unit='s'))
        a = max(0, icl - 16 * 3)   # 急落の 4 時間＋その前の少し（急落の中の山も数えるため）
        z = 0.3 * a4; d = 0; eh, el = H[a], Lo[a]; hi_i = a; last_hi = None; first = None
        for k in range(a + 1, min(ie + 2, len(H))):
            if k > icl and last_hi is not None and C[k] > last_hi: first = k; break
            if d >= 0 and H[k] >= eh: eh, hi_i = H[k], k
            if d <= 0 and Lo[k] <= el: el = Lo[k]
            if d >= 0 and eh - Lo[k] >= z and (hi_i < k or d == 0): last_hi = eh; d = -1; el = Lo[k]
            elif d <= 0 and H[k] - el >= z: d = 1; eh, hi_i = H[k], k
        OUT[key(e)] = dict(first=first, ie=ie, cut=(first is None or ie <= first + 1), ft=int(tm(idx[first:first + 1])[0]) if first is not None else None)
pickle.dump(OUT, open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3f.pkl', 'wb'))
print('候補', len(OUT), '切る', sum(x['cut'] for x in OUT.values()))
