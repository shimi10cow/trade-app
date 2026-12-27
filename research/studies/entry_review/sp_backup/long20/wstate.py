# The wave count as it could be known at each bar (12/26, user: "その段階でつけれるか").
# At every bar close t: take only the pivots confirmed by t (their position as known then), add the leg in progress
# (the extreme since the last confirmed pivot), run the same count, and read the state.
import os, sys, json, importlib, pandas as pd, numpy as np
sys.argv = ['x']; W = importlib.import_module('dwave')
TF = W.TF; ROWS = W.ROWS; T = W.d1t; H = W.d1.h.to_numpy(); L = W.d1.l.to_numpy(); BL = W.BL
def known(t):
    last = {}
    for r in ROWS:
        if r[4] <= t: last[r[0]] = r
    P = sorted(last.values(), key=lambda r: r[2]); A = []
    for r in P:
        if A and A[-1][1] == r[1]:
            if (r[1] > 0 and r[3] > A[-1][3]) or (r[1] < 0 and r[3] < A[-1][3]): A[-1] = r
            continue
        A.append(r)
    return A
WIN = json.load(open(os.environ['WIN'])) if os.environ.get('WIN') else [[T[0], T[-1] + BL]]
ALL = []
for wa, wb in WIN:
  segs = []; prev = None
  for i in range(int(T.searchsorted(wa)), int(T.searchsorted(wb))):
      t = T[i] + BL                      # this bar has closed
      A = known(t)
      if len(A) < 3: continue
      # leg in progress after the last confirmed pivot
      lp = A[-1]; j0 = T.searchsorted(lp[2], 'right'); 
      if j0 <= i:
          if lp[1] > 0: k = j0 + int(np.argmin(L[j0:i + 1])); A = A + [[-1, -1, int(T[k]), float(L[k]), t]]
          else: k = j0 + int(np.argmax(H[j0:i + 1])); A = A + [[-1, 1, int(T[k]), float(H[k]), t]]
      W.count(A); s = W.STATE
      if s['rec'] is None: continue
      v = s['v']; n = s['wave']; P = A[-1]; up = '上昇' if v > 0 else '下降'; other = '下降' if v > 0 else '上昇'
      if s['brk'] is None:
          if P[1] == v and P[2] == s['rec'][2]: lab, kind = f'{up} {n}波', 'w'
          else:
              lo = min((q for q in s['pend'] if q[1] != v), key=lambda q: v * q[3], default=None)
              if lo is not None and W.wave_ok(s['rec'], lo, v, s['rin'], s['corr'], s['dref']): lab, kind = f'{up} {n + 1}波（調整）', 'c'
              else: lab, kind = f'{up} {n}波の小さい押し', 'w'
      else:
          b = s['brk']
          if not b['hadHigh']: alt = 1 if P[1] != v else 2
          else: alt = 2 if P[1] == v else 3
          lab, kind = f'仮：{up}の調整 {n + 1}波／{other}なら{alt}波', 'b'
      if lab != prev: segs.append([int(t), v, lab, kind]); prev = lab
  ALL.append(segs)
if os.environ.get('WIN'): json.dump(ALL, open(os.environ['WOUT'], 'w'), ensure_ascii=False)
else: segs = ALL[0]; json.dump(segs, open(f'{W.SP}/long20/wstate_{TF}.json', 'w'), ensure_ascii=False)
print(TF, len(segs))
for x in segs[-25:]: print(pd.Timestamp(x[0] * 60, unit='s').strftime('%Y-%m-%d'), x[2])
