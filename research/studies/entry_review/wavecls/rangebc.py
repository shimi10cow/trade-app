# 12/27 (user: 「B と C で一回やってみる。該当するものを上げて」): range measures per entry, 4H and 日足, counts as known at the entry.
#  window = the last NB bars of that TF. B = times the 起点 switched view (buy <-> sell) in the window.
#  C = |last wave point - first wave point| / sum of |moves between wave points| in the window (both views' points, by time).
#  box = highest / lowest wave point in the window. Output results/<W>/range_bc.json. Parameters: NB (60).
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
W = os.environ.get('WNAME', 'wide_std'); D = os.path.join(HERE, '..', 'results', W); NB = int(os.environ.get('NB', '60'))
BL = {'H4': 240, 'D1': 1440}
def meas(M, now, tf):
    t0 = now - NB * BL[tf] * (7 / 5 if tf == 'D1' else 7 / 5)   # bars → minutes, weekends included
    M = sorted([m for m in M if m['t'] >= t0], key=lambda m: m['t'])
    org = [m['vw'] for m in M if m['txt'] == '起点']
    B = sum(1 for a, b in zip(org, org[1:]) if a != b)
    P = []
    for m in M:
        if P and P[-1][0] == m['t']: continue
        P.append((m['t'], m['p']))
    path = sum(abs(b[1] - a[1]) for a, b in zip(P, P[1:]))
    C = abs(P[-1][1] - P[0][1]) / path if len(P) >= 3 and path > 0 else None
    return dict(B=B, C=None if C is None else round(C, 3), n=len(P), hi=max(p for _, p in P) if P else None, lo=min(p for _, p in P) if P else None, t0=int(t0))
def one(x):
    import vnow, pagetime
    te = x['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now, upto='H4')
    return dict(te=te, v=x['v'], mfe=x['mfe'], bc={tf: meas(S[tf], now, tf) for tf in ('H4', 'D1')})
if __name__ == '__main__':
    L = json.load(open(f'{D}/labels.json'))
    with Pool(4) as p: R = p.map(one, L, chunksize=20)
    json.dump(R, open(f'{D}/range_bc.json', 'w'), ensure_ascii=False); print('bc', len(R))
