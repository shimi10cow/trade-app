# 12/26: the wide population (place + M15 trigger only, results/wide/wide.json) with the as-of wave counts (v4) per TF, and for every
# standard filter whether adding that filter alone drops it (drop = [...]) and whether the full standard keeps it (std).
import json, os, sys
SYM = os.environ.get('SYM', 'EURUSD')   # 12/30 通貨（初期 EURUSD、あなた「AUDUSD もユーロドルと全く同じで」）
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
R = os.path.join(HERE, '..', 'results', os.environ.get('WNAME', 'wide'))
F = ['BR', 'H1S', 'FX3', 'RUNW', 'RUNMAX', 'IMPX', 'CTR', 'OPP', 'LH', 'HZX']
key = lambda e: (e['te'], e['v'])
E = json.load(open(f'{R}/wide.json')); F = [f for f in F if os.path.exists(f'{R}/{f}.json')]   # 12/27: WONLY runs have no filter variants
K = {f: {key(e) for e in json.load(open(f'{R}/{f}.json'))} for f in F}
STD = {key(e) for e in json.load(open(f'{R}/std.json'))} if os.path.exists(f'{R}/std.json') else set()
def state(M, v, te):
    run = [m for m in M if m['vw'] == v and '途中' in m['txt'] and m['t'] <= te]
    pb = [m for m in M if m['vw'] == v and 'なら' in m['txt'] and m['t'] <= te]
    org = [m for m in M if m['vw'] == v and m['txt'] == '起点' and m['t'] <= te]
    if not run: return None
    n = int(''.join(c for c in run[-1]['txt'] if c.isdigit()))
    return dict(ph='押し' if pb and pb[-1]['t'] >= run[-1]['t'] else '推進', n=n + 1 if pb and pb[-1]['t'] >= run[-1]['t'] else n, org=org[-1]['t'] if org else None)
# 12/28 (user: 1 波・3 波の長さ「5 波で入る時は 3 波の長さも重要、伸びすぎてたらきつい」、1 波割れ「4 波の安値が 1 波の高値より下、
#  4 波が終わると思って買うわけやから、その時点で 1 波を下回ってるか。ヒゲでいい。今の数えだけ」): per TF and view, in the current count
#  (marks after the last 起点, as known at the entry): w1 = |1 - 起点|, w3 = |3 - 2| (ATR14 of that TF, last closed bar), r31 = w3 / w1,
#  b1 = the wave-4 price (confirmed 4, or 4（なら） = its low so far) beyond wave 1 against the view (buy: 4 below 1), b1x = by how much (ATR).
import numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/s/784052288241/scratchpad'); from rvlib import server_to_jst_min
_m = pd.read_pickle(f'/tmp/claude-0/s/784052288241/scratchpad/{SYM}_long_server.pkl'); _AT = {}
for _tf, _r, _mn in (('W1', '1W', 7 * 1440), ('D1', '1D', 1440), ('H4', '4h', 240), ('H1', '1h', 60)):
    _X = _m.resample(_r).agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna(); _J = np.asarray(server_to_jst_min(pd.DatetimeIndex(_X.index)) + _mn)
    _tr = np.maximum(_X.h - _X.l, np.maximum(abs(_X.h - _X.c.shift()), abs(_X.l - _X.c.shift()))); _AT[_tf] = (_J, _tr.rolling(14).mean().values)
def ew(M, v, te, tf):
    ms = [m for m in M if m['vw'] == v and m['t'] <= te]; o = [i for i, m in enumerate(ms) if m['txt'] == '起点']
    if not o: return None
    ms = ms[o[-1]:]; P = {}
    for m in ms:
        d = ''.join(c for c in m['txt'] if c.isdigit())
        if d: P[int(d)] = m['p']
    J, A = _AT[tf]; k = J.searchsorted(te, 'right') - 1; a = float(A[k]) if k >= 0 else None
    if not a or a != a: return None
    w1 = abs(P[1] - ms[0]['p']) / a if 1 in P else None; w3 = abs(P[3] - P[2]) / a if 3 in P and 2 in P else None
    b1 = bool(v * (P[4] - P[1]) < 0) if 4 in P and 1 in P else None
    return dict(w1=None if w1 is None else round(w1, 2), w3=None if w3 is None else round(w3, 2), r31=round(w3 / w1, 2) if w1 and w3 else None,
                b1=b1, b1x=round(v * (P[1] - P[4]) / a, 2) if b1 is not None else None)
# 1/2 LWPART=N (user: 「止まらんように工夫して、途中から再開できるようにしてほしい」): save every N entries to a part file and skip the parts already
#  saved, so a machine restart resumes where it stopped. Each entry is computed the same way, so labels.json is unchanged. Off by default (0).
LWPART = int(os.environ.get('LWPART', '0')); PD = f"/tmp/claude-0/s/784052288241/scratchpad/lwparts/{os.environ.get('WNAME', 'wide')}"
if LWPART: os.makedirs(PD, exist_ok=True)
def _one(e):
    te = e['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now)
    return (dict(te=te, v=e['v'], mfe=e['mfe'], R=e['R'], Ra4=e['Ra4'], line=e['line'], trig=e['trig'],
                    lab={tf: dict(own=state(M, e['v'], te), opp=state(M, -e['v'], te)) for tf, M in S.items()},
                    drop=[f for f in F if key(e) not in K[f]], std=key(e) in STD,
                    ew={tf: dict(own=ew(M, e['v'], te, tf), opp=ew(M, -e['v'], te, tf)) for tf, M in S.items()}))
out = []
if LWPART:
    for a in range(0, len(E), LWPART):
        pf = f'{PD}/p{a:06d}_{len(E)}.json'
        if not os.path.exists(pf):
            json.dump([_one(e) for e in E[a:a + LWPART]], open(pf + '.tmp', 'w'), ensure_ascii=False); os.replace(pf + '.tmp', pf)
        out += json.load(open(pf)); print(a, file=sys.stderr)
else:
    for k, e in enumerate(E):
        out.append(_one(e))
        if k % 300 == 0: print(k, file=sys.stderr)
json.dump(out, open(f'{R}/labels.json', 'w'), ensure_ascii=False); print(len(out), 'std', sum(x['std'] for x in out), 'of', len(STD))
