# 12/26 (user: その時点の数え): at every 4H close (allowed years only), the as-known-then state of each view on each timeframe vs the
# final (hindsight v2) count at the same moment. Used to pick review items where the two differ (「欲しいデータのところだけ」).
# State of a view at t: the wave number price is in. As-of: the last running record 「n（途中）」 → n; with a pullback after it
# 「n+1（なら）」 → n+1; just restarted (起点 only) → 0. Hindsight: the number of the next final mark after t (起点 next → 0: the view is
# over and price is on its way to a new 起点). Also the 起点 each count runs from.
import os, sys, json, multiprocessing as mp, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import vnow, paths
HOLD = (2008, 2015, 2020); TFS = ('W1', 'D1', 'H4', 'H1')
for tf in TFS: vnow.load(tf)
HM = {tf: json.load(open(f'{paths.OUT}/vwave_{tf}.json')) for tf in TFS}
num = lambda s: int(''.join(ch for ch in s if ch.isdigit()) or 0)
def asof_state(ms, v):
    mv = [m for m in ms if m['vw'] == v]
    if not mv: return None
    org = next((m for m in reversed(mv) if m['txt'] == '起点'), None)
    run = [m for m in mv if m['txt'].endswith('（途中）')]; nar = [m for m in mv if m['txt'].endswith('（なら）')]
    if run: st = num(run[-1]['txt']) + (1 if nar and nar[-1]['t'] >= run[-1]['t'] else 0)
    else: st = 0
    return st, org['t'] if org else None
import bisect
HV = {(tf, v): [m for m in HM[tf] if m['vw'] == v] for tf in TFS for v in (1, -1)}
HT = {k: [m['t'] for m in x] for k, x in HV.items()}
HO = {k: [m['t'] for m in x if m['txt'] == '起点'] for k, x in HV.items()}
def hind_state(tf, v, t):
    k = (tf, v); i = bisect.bisect_right(HT[k], t)
    if i >= len(HV[k]): return None
    nxt = HV[k][i]; j = bisect.bisect_right(HO[k], t)
    return (0 if nxt['txt'] == '起点' else num(nxt['txt'])), (HO[k][j - 1] if j else None)
def one(t):
    S = vnow.snapshot(t); out = []
    for tf in TFS:
        for v in (1, -1):
            a = asof_state(S[tf], v); h = hind_state(tf, v, t)
            if a and h: out.append((t, tf, v, a[0], a[1], h[0], h[1]))
    return out
if __name__ == '__main__':
    W = vnow.load('H4'); T = [int(x) + 240 for x in W.d1t]
    T = [t for t in T if pd.Timestamp(t * 60, unit='s').year not in HOLD and pd.Timestamp(t * 60, unit='s').year >= 2004]
    with mp.get_context('fork').Pool(4) as P: R = P.map(one, T, chunksize=200)
    rows = [r for x in R for r in x]
    json.dump(rows, open(f'{paths.OUT}/vstudy.json', 'w')); print(len(T), len(rows))
