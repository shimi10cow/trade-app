# D1 wave count (DECISION_TREE A1, 12/26).
# Waves are counted from the start of a D1 trend. Each new record high (up trend) closes an impulse (odd) wave;
# the lowest low between two record highs is the end of the correction (even) wave.
# The trend flips only when: price closes below the 押し安値 (the correction low before the last record high),
# then makes a lower high, then makes a new low below the low it made after the break.
# If price makes a new record high before that new low, the count simply continues (no restart).
import json, sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
SYM = os.environ.get('SYM', 'EURUSD')   # 12/30 通貨（初期 EURUSD、あなた「AUDUSD もユーロドルと全く同じで」）
SP = paths.OUT
D = json.load(open(f'{paths.DOW}/dow_{SYM}_D1.json'))
ROWS = D['piv']
last = {}
for r in D['piv']: last[r[0]] = r            # final position of each pivot
P = sorted(last.values(), key=lambda r: r[2])
# keep strict alternation (merge same-side runs to the extreme)
A = []
for r in P:
    if A and A[-1][1] == r[1]:
        if (r[1] > 0 and r[3] > A[-1][3]) or (r[1] < 0 and r[3] < A[-1][3]): A[-1] = r
        continue
    A.append(r)
m = pd.read_pickle(paths.pkl())
d1 = m.resample('1D').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
# JST minute of a D1 bar = server day + 6h (checked: pivot 2003-08-01 06:00 JST = server 2003-08-01)
d1t = (((d1.index - pd.Timestamp(0)) // pd.Timedelta('1min')) + 360).to_numpy()
TF = os.environ.get('TF', 'D1'); BL = 1440
if TF in ('H4', 'H1'):   # 12/26: H1 the same way as H4 (its own Dow json, its own bars)
    D = json.load(open(f'{paths.DOW}/dow_{SYM}_{TF}.json')); ROWS = D['piv']; last = {}
    for r in ROWS: last[r[0]] = r
    P = sorted(last.values(), key=lambda r: r[2]); A = []
    for r in P:
        if A and A[-1][1] == r[1]:
            if (r[1] > 0 and r[3] > A[-1][3]) or (r[1] < 0 and r[3] < A[-1][3]): A[-1] = r
            continue
        A.append(r)
    d1 = m.resample('4h' if TF == 'H4' else '1h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    d1t = (((d1.index - pd.Timestamp(0)) // pd.Timedelta('1min')) + 360).to_numpy(); BL = 240 if TF == 'H4' else 60
if TF == 'W1':
    # 12/26 (user): weekly first. A week = Monday..Sunday of the server day; its time = its first D1 bar (as the page builds it)
    wk = ((d1t - 360) // 1440 + 3) // 7
    g = pd.DataFrame({'t': d1t, 'o': d1.o.to_numpy(), 'h': d1.h.to_numpy(), 'l': d1.l.to_numpy(), 'c': d1.c.to_numpy(), 'w': wk}).groupby('w')
    W = pd.DataFrame({'t': g.t.first(), 'o': g.o.first(), 'h': g.h.max(), 'l': g.l.min(), 'c': g.c.last()}).reset_index(drop=True)
    sys.path.insert(0, os.path.join(paths.ER, '..', '..', 'env_recognition')); import pivots as PV
    ev = (__import__('pivfix').pivot_events if (os.environ.get('PIVFIX') == '1' and TF in os.environ.get('PFTF', 'W1,D1,H4,H1').split(',')) else PV.pivot_events)(W, start=10); T = W.t.to_numpy()
    rows = [[e['id'], 1 if e['kind'] == 'hi' else -1, int(T[e['idx']]), e['price'], int(T[e['available_idx']])] for e in ev]
    json.dump({'tf': 'W1', 'piv': rows, 'st': []}, open(f'{paths.OUT}/dow_{SYM}_W1.json', 'w'))
    last = {}
    for r in rows: last[r[0]] = r
    P = sorted(last.values(), key=lambda r: r[2]); A = []
    for r in P:
        if A and A[-1][1] == r[1]:
            if (r[1] > 0 and r[3] > A[-1][3]) or (r[1] < 0 and r[3] < A[-1][3]): A[-1] = r
            continue
        A.append(r)
    d1 = W.set_index('t')[['o', 'h', 'l', 'c']]; d1t = T; BL = 10080; ROWS = rows
d1c = d1.c.to_numpy()
# 12/26 (user: 押し安値 / 戻り高値 for the view end on a finer swing, H4 2009-03 / 2023-09 / H1 2018-11): FK = finer pivots
# (FK x ATR7) used only for where a view ends, not for counting (off when empty)
FK = os.environ.get('FK', ''); FKTF = os.environ.get('FKTF', 'H4,H1').split(','); ROWSF = None; AF = None
if FK and TF in FKTF:
    sys.path.insert(0, os.path.join(paths.ER, '..', '..', 'env_recognition')); import pivots as PV
    _X = d1.reset_index(drop=True); _a7, _ = PV.indicators(_X); _ev = PV.pivot_events(_X, start=10, th=float(FK) * _a7)
    ROWSF = [[e['id'], 1 if e['kind'] == 'hi' else -1, int(d1t[e['idx']]), e['price'], int(d1t[e['available_idx']])] for e in _ev]
    _last = {}
    for r in ROWSF: _last[r[0]] = r
    AF = sorted(_last.values(), key=lambda r: r[2])
PK = os.environ.get('PK', '1.5' if TF == 'D1' else None)   # 12/26 (user's D1 points): D1 swings a little finer than the 1.9 ATR7 Dow
if PK and ':' in PK: PK = dict(x.split(':') for x in PK.split(',')).get(TF)     # per timeframe, e.g. 'D1:1.9,H4:1.5,H1:1.9'
# 12/26 (user: 「欲しい所でダウの点が取れていない」, D1 2016-08): after a shock bar (Brexit) ATR7 jumps and the threshold with it, so no
# swing confirms for months. PKC caps the ATR used for the threshold at PKC x the 50-bar ATR (off when empty).
PKC = os.environ.get('PKC', '')
# 12/26: when the pivots are computed here (PK, and always on W1) their times are server + 6 h; marks are converted to the page's
# Japan time at the end (pagetime.py). The page's own Dow files are already in page time (PK empty).
CONV = bool(PK) or TF == 'W1'
if PK and TF != 'W1':
    sys.path.insert(0, os.path.join(paths.ER, '..', '..', 'env_recognition')); import pivots as PV
    X = d1.reset_index(drop=True); a7, _ = PV.indicators(X)
    if PKC:
        pc = X.c.shift(1); tr = pd.concat([X.h - X.l, (X.h - pc).abs(), (X.l - pc).abs()], axis=1).max(axis=1)
        a50 = tr.rolling(50, min_periods=7).mean().to_numpy(); a7 = np.where(np.isnan(a50), a7, np.minimum(a7, float(PKC) * a50))
    __import__('pivfix').TH = float(PK); __import__('pivfix').Y = float(os.environ.get('PFY', '0')) if TF in os.environ.get('PFYTF', 'H4,H1').split(',') else 0.0
    ev = (__import__('pivfix').pivot_events if (os.environ.get('PIVFIX') == '1' and TF in os.environ.get('PFTF', 'W1,D1,H4,H1').split(',')) else PV.pivot_events)(X, start=10, th=float(PK) * a7)
    ROWS = [[e['id'], 1 if e['kind'] == 'hi' else -1, int(d1t[e['idx']]), e['price'], int(d1t[e['available_idx']])] for e in ev]
    last = {}
    for r in ROWS: last[r[0]] = r
    P = sorted(last.values(), key=lambda r: r[2]); A = []
    for r in P:
        if A and A[-1][1] == r[1]:
            if (r[1] > 0 and r[3] > A[-1][3]) or (r[1] < 0 and r[3] < A[-1][3]): A[-1] = r
            continue
        A.append(r)
def first_close_beyond(t0, t1, lvl, side):
    # first D1 close below lvl (side<0) / above lvl (side>0) with bar time in [t0, t1]
    import numpy as np
    i0 = d1t.searchsorted(t0); i1 = d1t.searchsorted(t1, 'right')
    for i in range(i0, i1):
        if (side < 0 and d1c[i] < lvl) or (side > 0 and d1c[i] > lvl): return int(d1t[i])
    return None

import numpy as np, os
d1h = d1.h.to_numpy(); d1l = d1.l.to_numpy()
ma20 = d1.c.rolling(20).mean().to_numpy()
tr = np.maximum(d1h - d1l, np.maximum(abs(d1h - np.r_[d1c[0], d1c[:-1]]), abs(d1l - np.r_[d1c[0], d1c[:-1]])))
atr = pd.Series(tr).rolling(14).mean().to_numpy()
NB = int(os.environ.get('NB', '2')); MAX = float(os.environ.get('MAX', '0.7'))   # 12/26: W1 0.3 → 0.7 (user's 2022-05 wave)
if TF != 'W1' and 'MAX' not in os.environ: MAX = 99.0
if TF != 'W1' and 'NB' not in os.environ: NB = 1
def di(t): return max(0, min(len(d1t) - 1, d1t.searchsorted(t, 'right') - 1))
def is_wave(top, lo, v):
    # DN 2: a correction counts as a wave only if it pulls back to near the D1 20MA and has some width
    i0, i1 = di(top[2]), di(lo[2])
    if i1 - i0 < NB: return False
    m, a = ma20[i1], atr[i1]
    if np.isnan(m): return True
    return v * (lo[3] - m) <= MAX * a

HB = os.environ.get('HB', '1') == '1'
FLIP = os.environ.get('FLIP', 'slow' if TF == 'W1' else 'dow')   # 12/26 (user's D1 points): D1 turns with its own Dow like H4
RC = os.environ.get('RC', '0' if TF == 'D1' else '1') == '1'
CYC = os.environ.get('CYC', '0') == '1'   # 12/26 (user): not used — keep counting while the trend goes on
RESET = os.environ.get('RESET', '1' if TF == 'W1' else '0') == '1'   # 12/26 (user, W1 2017): after a slow turn, count the new trend from its origin with every swing
W3 = os.environ.get('W3', '1') == '1'   # 12/26 (user, W1 2018/2022/2023): wave 3 runs long — it cannot end until it is clearly past the end of wave 1
W3K = float(os.environ.get('W3K', '1.0'))   # 'clearly' = at least this many ATR14 past wave 1's end
def wave_ok(rec, lo, v, rin, corr, dref, wave=0, L1=None, BK=None):
    # 12/26 (user, W1 2018/2021/2022/2023): the first wave end after a turn is confirmed must be clearly past the broken level
    if W3 and BK is not None and v * (rec[3] - BK) < W3K * atr[di(rec[2])]: return False
    if W3 and wave == 3 and L1 is not None and v * (rec[3] - L1) < W3K * atr[di(rec[2])]: return False
    # 12/26 (user): a record only ends a wave if the pullback after it goes beyond the last swing inside the leg
    # (down trend: the bounce must break the lower high made just before the new low). Otherwise the leg simply continues.
    if not is_wave(rec, lo, v): return False
    if not HB or rin is None or rin is corr or rin is dref: return True
    return v * (lo[3] - rin[3]) < 0
def count(A):
    out = []; trends = []
    v = 1 if A[1][3] > A[0][3] else -1
    org = A[0]; rec = A[1]; corr = None; dref = None; wave = 1; brk = None; rin = None; lastopp = None; L1 = None; BK = None
    trends.append(dict(t=org[2], side=v, ot=org[2], op=org[3], first=True))
    omark = dict(t=org[2], p=org[3], txt='起点'); out.append(omark)
    pend = [rec]
    for r in A[2:]:
        same = (r[1] == v)
        if wave == 1 and dref is None and not same and v * (r[3] - org[3]) < 0:
            org = r; omark.update(t=r[2], p=r[3]); trends[-1].update(ot=r[2], op=r[3]); rec = None; pend = []; continue
        if rec is None:
            if same: rec = r; pend = [r]; rin = lastopp
            else: lastopp = r
            continue
        if same and v * (r[3] - rec[3]) > 0:                 # new record
            if brk and RESET and brk['hadHigh'] is False and v * (brk['low'][3] - (dref or org)[3]) < 0:
                # 12/26 (user, W1 2009): it broke the 戻り高値, made a high beyond it, then a new low — the old count is reset:
                # the high is the new origin and this leg is wave 1 (a range-like turn, not the old trend going on)
                hx = brk['low']; out.append(dict(t=rec[2], p=rec[3], txt=str(wave)))
                out.append(dict(t=r[2], p=r[3], txt=('高値更新→ここから数え直し' if v > 0 else '安値更新→ここから数え直し')))
                omark = dict(t=hx[2], p=hx[3], txt='起点'); out.append(omark); trends.append(dict(t=r[2], side=v, ot=hx[2], op=hx[3]))
                org = hx; dref = hx; corr = None; wave = 1; rin = None; lastopp = None; L1 = None; brk = None; rec = r; pend = [r]
                continue
            if brk: out.append(dict(t=r[2], p=r[3], txt=('押し安値を割ったが高値更新 → 数え直さない（レンジ気味・要検討）' if v > 0 else '戻り高値を超えたが安値更新 → 数え直さない（レンジ気味・要検討）'))); brk = None
            lo = min((q for q in pend if q[1] != v), key=lambda q: v * q[3], default=None)
            if lo is not None and wave_ok(rec, lo, v, rin, corr, dref, wave, L1, BK):
                BK = None
                if wave == 1: L1 = rec[3]
                out.append(dict(t=rec[2], p=rec[3], txt=str(wave))); out.append(dict(t=lo[2], p=lo[3], txt=str(wave + 1)))
                corr = lo; wave += 2
                if CYC and wave > 5:
                    # 12/26 (user, H4 2005-02): Elliott 1-5 — after wave 5 and its correction, the correction's end starts a new 1
                    out[-1] = dict(t=lo[2], p=lo[3], txt='起点'); omark = out[-1]; org = lo; wave = 1; L1 = None; BK = None
            if lo is not None: dref = lo      # Dow 押し安値 = the low just before the new high (every pivot, 1.9 ATR7)
            rin = pend[-1] if len(pend) > 1 and pend[-1][1] != v else lastopp
            rec = r; pend = [r]
            continue
        pend.append(r)
        if not same: lastopp = r
        if same:
            if brk is not None and brk['low'][2] < r[2]: brk['hadHigh'] = True
            continue
        ref = dref if dref is not None else org
        if brk is None:
            if v * (r[3] - ref[3]) < 0:
                tb = first_close_beyond(rec[2], r[2] + BL, ref[3], -v)
                if tb is not None and FLIP == 'dow':
                    # 12/26 (user): H4 is read with its own Dow — the trend turns as soon as a close breaks the 押し安値
                    out.append(dict(t=rec[2], p=rec[3], txt=str(wave)))
                    v = -v
                    out.append(dict(t=tb, p=ref[3], txt=('下降に転換（ダウ）' if v < 0 else '上昇に転換（ダウ）')))
                    trends.append(dict(t=tb, side=v, ot=rec[2], op=rec[3]))
                    omark = dict(t=rec[2], p=rec[3], txt='起点'); out.append(omark)
                    org = rec; dref = rec; corr = None; wave = 1; rin = None; lastopp = None; brk = None; L1 = None
                    if RC:   # 12/26 (user, D1 2010): the swings from the origin before the turn are the new trend's 1・2
                        io = next(i for i, x in enumerate(A) if x is org); ir = next(i for i, x in enumerate(A) if x is r)
                        if ir - io >= 3:
                            sub, _ = count(A[io:ir + 1]); S2 = globals()['STATE']
                            if S2['v'] == v and S2['brk'] is None and S2['rec'] is r:
                                out += [m for m in sub if m['txt'] != '起点' and not m['txt'].endswith('（途中）')]
                                corr, wave, rin, pend, L1 = S2['corr'], S2['wave'], S2['rin'], S2['pend'], S2['L1']
                                dref = S2['dref'] if S2['dref'] is not None else org; rec = r
                                continue
                    rec = r; pend = [r]
                    continue
                if tb is not None: brk = dict(t=tb, low=r, hadHigh=False); out.append(dict(t=tb, p=ref[3], txt=('押し安値を割った（まだ数え直さない）' if v > 0 else '戻り高値を超えた（まだ数え直さない）')))
        elif v * (r[3] - brk['low'][3]) < 0:
            if brk['hadHigh']:
                out.append(dict(t=rec[2], p=rec[3], txt=str(wave)))
                lh = max((q for q in pend if q[1] == v and q[2] > brk['low'][2]), key=lambda q: v * q[3])
                tf = first_close_beyond(lh[2], r[2] + BL, brk['low'][3], -v) or r[2]
                v = -v
                out.append(dict(t=tf, p=brk['low'][3], txt=('下降に確定（安値更新）' if v < 0 else '上昇に確定（高値更新）')))
                trends.append(dict(t=tf, side=v, ot=rec[2], op=rec[3]))
                omark = dict(t=rec[2], p=rec[3], txt='起点'); out.append(omark)
                n0 = 1
                if RC:   # swings from the origin to the breaking leg that pass the wave rules are waves of the new trend too
                    io = next(i for i, x in enumerate(A) if x is rec); ib = next(i for i, x in enumerate(A) if x is brk['low'])
                    if ib - io >= 3:
                        sub, _ = count(A[io:ib + 1]); S2 = globals()['STATE']
                        if S2['v'] == v and S2['brk'] is None:
                            out += [m for m in sub if m['txt'] != '起点' and not m['txt'].endswith('（途中）')]; n0 = S2['wave']
                L1 = brk['low'][3] if n0 == 1 else None
                out.append(dict(t=brk['low'][2], p=brk['low'][3], txt=str(n0))); out.append(dict(t=lh[2], p=lh[3], txt=str(n0 + 1)))
                BK = brk['low'][3]; corr = lh; dref = lh; wave = n0 + 2; rin = lastopp; rec = r; pend = [r]; brk = None
            else:
                brk['low'] = r
    globals()['STATE'] = dict(v=v, wave=wave, rec=rec, brk=brk, corr=corr, pend=pend, org=org, rin=rin, dref=dref, L1=L1, BK=BK)
    if rec is not None: out.append(dict(t=rec[2], p=rec[3], txt=str(wave) + '（途中）'))
    return out, trends

out, trends = count(A)
out.sort(key=lambda o: o['t'])
json.dump(dict(marks=out, trends=trends), open(f'{paths.OUT}/dwave' + ('' if TF == 'D1' else '_' + TF) + '.json', 'w'), ensure_ascii=False)
for o in out[:60]: print(pd.Timestamp(o['t'] * 60, unit='s').strftime('%Y-%m-%d'), round(o['p'], 5), o['txt'])
print(len(out), 'marks', len(trends), 'trends')
