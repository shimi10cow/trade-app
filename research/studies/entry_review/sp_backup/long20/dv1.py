"""Discretion EA v1 (EURUSD, 2003-2026).  Rules written from the user's interview (docs/DISCRETION_NOTES.md), numbers NOT tuned.
Buy (sell mirrored), trend direction only:
 1 H4 major Dow = up (existing pivots/dow_trend).  An H4 pullback starts when an H4 swing high is confirmed/relocated in that trend;
   it ends when an H4 bar closes above that high, a newer H4 high appears, or the H4 trend reverses.
 2 Lateness: H4 breakouts since the turn (0 = buying for wave 3, 1 = wave 5, 2+ = later) and the H1 SMA20/75 golden-cross pullback count.
   Late (breakouts >= 2 or H1 pullback >= 3) -> the correction end must be a correction-TL break (not just a Dow turn).
 4 Correction end (any): H4 correction-TL break, H1 correction-TL break, H1 provisional Dow turn up.
 5 Trigger on M15 at/after 4: M15 correction-TL break or M15 provisional Dow turn up.  First trigger per pullback, entry at the M15 close.
 6 Room: nearest resistance (D1 swing high not closed above, max 1 year; H4 high touched 2+ times within 0.25 ATR, 90 days)
   must be >= 3R away.  R = entry - pullback low (no stop is placed for the main evaluation).
 3 Pullback location (gateway / 2-touch H4 line) is a feature only.
Evaluation without a stop: MFE / MAE (R and ATR(H4)) over 10 days, and whether +3R comes before the pullback low is broken.
Also a simple managed version: stop = pullback low, trail to the latest confirmed H4 swing low after +1R, max 20 days.
python3 dv1.py  (in long20)"""
import sys, pickle, numpy as np, pandas as pd
SP = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
sys.path.insert(0, '/home/user/trade-app'); sys.path.insert(0, SP)
from research.env_recognition import pivots as PV
from rvlib import areas, server_to_jst_min

SPR = 0.0001
m = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl')
agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
H1 = m.resample('1h').agg(agg).dropna(); H4 = m.resample('4h').agg(agg).dropna()
D1 = m.resample('1D').agg(agg).dropna(); D1 = D1[D1.index.dayofweek < 5]
DW = pickle.load(open('dv1_dow.pkl', 'rb'))
T15c = (m.index + pd.Timedelta(minutes=15)).values; H1c = (H1.index + pd.Timedelta(hours=1)).values
H4c = (H4.index + pd.Timedelta(hours=4)).values; D1c = (D1.index + pd.Timedelta(days=1)).values
n = len(m)


def atr(X, p=14):
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); return tr.rolling(p).mean().values


A4 = atr(H4)
CT = pd.read_pickle('EURUSD_ctl.pkl')            # H1 / M15 correction-TL breaks (te = bar close, server)


def ctl(X, s, N, k=2, depth=1.0):                # same definition as ctl_events.py (DISCRETIONARY_RULES §8 style)
    hi = X.h.values if s > 0 else -X.l.values; lo = X.l.values if s > 0 else -X.h.values; cl = X.c.values if s > 0 else -X.c.values
    at = atr(X); mm = len(X); piv = np.zeros(mm, bool)
    for i in range(k, mm - k): piv[i] = hi[i] >= hi[i - k:i + k + 1].max()
    ev = []; used = set()
    for t in range(N, mm):
        w = np.arange(t - N, t - k); pw = w[piv[w]]
        if len(pw) < 2: continue
        a = pw[np.argmax(hi[pw])]
        if a in used: continue
        later = pw[pw > a]
        if not len(later): continue
        sl = (hi[later] - hi[a]) / (later - a); j = later[np.argmax(sl)]; kk = sl.max()
        if kk >= 0 or lo[a:t].min() > hi[a] - depth * at[t - 1]: continue
        seg = np.arange(j + 1, t)
        if len(seg) and np.any(cl[seg] > hi[a] + kk * (seg - a)): used.add(a); continue
        if cl[t] > hi[a] + kk * (t - a): used.add(a); ev.append(t)
    return ev


# --- per-side event times (bar close, server) ---
ctl4 = {s: np.sort(H4c[ctl(H4, s, 40)]) for s in (1, -1)}
ctl1 = {s: np.sort(CT[(CT.tf == 'H1') & (CT.s == s)].te.values) for s in (1, -1)}
ctl15 = {s: np.sort(CT[(CT.tf == 'M15') & (CT.s == s)].te.values) for s in (1, -1)}
def turns(prv, closes, s):
    x = prv == s; st = x & ~np.r_[False, x[:-1]]; return np.sort(closes[st])
dow1 = {s: turns(DW['H1']['prv'], H1c, s) for s in (1, -1)}
dow15 = {s: turns(DW['M15']['prv'], T15c, s) for s in (1, -1)}
def first_after(arr, t0, t1):
    k = np.searchsorted(arr, t0, side='left'); return arr[k] if k < len(arr) and arr[k] < t1 else None

# --- H1 SMA20/75 golden-cross pullback count (H1 swing lows since the cross, existing pivots) ---
ma20 = H1.c.rolling(20).mean().values; ma75 = H1.c.rolling(75).mean().values
p1 = PV.pivot_events(H1, 'H1')
gcx = {}
for s in (1, -1):
    d = s * (ma20 - ma75); pos = d > 0; start = np.where(pos & ~np.r_[False, pos[:-1]])[0]
    gcx[s] = (pos, start)
plo = {1: np.array([(e['available_idx'], e['idx']) for e in p1 if e['action'] == 'confirm' and e['kind'] == 'lo']),
       -1: np.array([(e['available_idx'], e['idx']) for e in p1 if e['action'] == 'confirm' and e['kind'] == 'hi'])}
def pullback_no(s, tq):
    j = np.searchsorted(H1c, tq, side='right') - 1; pos, start = gcx[s]
    if j < 80 or not pos[j]: return 0
    g = start[np.searchsorted(start, j, side='right') - 1]
    a = plo[s]; return int(((a[:, 0] <= j) & (a[:, 1] >= g)).sum()) + 1   # current pullback = swing lows already made + 1

# --- resistance levels ---
pD = PV.pivot_events(D1, 'D1'); pH4 = PV.pivot_events(H4, 'H4')
def piv_table(evs, kind):
    last = {}
    for e in evs:
        if e['kind'] == kind: last[e['id']] = e
    return [(e['available_idx'], e['idx'], e['price']) for e in last.values()]
# note: relocations are folded into the final position, but a level is only used once it is known (available_idx) and
# for D1 we take the pivot as known only after its final relocation (conservative, causal).
Dhi = {1: piv_table(pD, 'hi'), -1: piv_table(pD, 'lo')}; H4hi = {1: piv_table(pH4, 'hi'), -1: piv_table(pH4, 'lo')}
def room(s, tq, en):
    jd = np.searchsorted(D1c, tq, side='right') - 1; j4 = np.searchsorted(H4c, tq, side='right') - 1
    cD = s * D1.c.values; c4 = s * H4.c.values; lv = []
    for av, ix, p in Dhi[s]:
        P = s * p
        if av <= jd and ix >= jd - 260 and P > en and (ix + 1 > jd or cD[ix + 1:jd + 1].max() < P): lv.append(P)
    L = [(ix, s * p) for av, ix, p in H4hi[s] if av <= j4 and ix >= j4 - 540 and s * p > en]
    L = [(ix, P) for ix, P in L if ix + 1 > j4 or c4[ix + 1:j4 + 1].max() < P]
    for a in range(len(L)):
        for b in range(a + 1, len(L)):
            if abs(L[a][1] - L[b][1]) <= 0.25 * A4[j4]: lv.append(max(L[a][1], L[b][1]))
    return min(lv) if lv else np.inf

# --- H4 pullback episodes ---
ev4 = DW['H4']['ev']; maj4 = DW['H4']['maj']
eps = []
for s in (1, -1):
    kind = 'hi' if s > 0 else 'lo'; bo = 0
    starts = []
    for e in ev4:
        if e['machine'] == 'major' and e['action'] in ('REVERSAL', 'init_up', 'init_down'): bo = 0
        if e['machine'] == 'major' and e['action'] == 'BREAKOUT': bo += 1
        if e['machine'] == 'pivot' and e['kind'] == kind and maj4[e['idx']] == s:
            starts.append((e['idx'], s * e['price'], bo))
    for q, (k, P, b) in enumerate(starts):
        end = starts[q + 1][0] if q + 1 < len(starts) else len(H4) - 1
        c4 = s * H4.c.values
        for j in range(k + 1, end + 1):
            if c4[j] > P or maj4[j] != s: end = j; break
        eps.append(dict(s=s, k=k, P=P, bo=b, t0=H4c[k], t1=H4c[end]))
print('H4 pullbacks', len(eps))

hi15 = m.h.values; lo15 = m.l.values; cl15 = m.c.values
pivlo4 = {s: np.array(sorted((H4c[a], s * p) for a, ix, p in piv_table(pH4, 'lo' if s > 0 else 'hi'))) for s in (1, -1)}
rows = []
for E in eps:
    s, t0, t1 = E['s'], E['t0'], E['t1']
    c4 = first_after(ctl4[s], t0, t1); c1 = first_after(ctl1[s], t0, t1); d1 = first_after(dow1[s], t0, t1)
    cands = [(x, nm) for x, nm in ((c4, 'H4調整TL'), (c1, 'H1調整TL'), (d1, 'H1ダウ転換')) if x is not None]
    m_ = first_after(ctl15[s], t0, t1); dm = first_after(dow15[s], t0, t1)
    base = min([x for x in (m_, dm) if x is not None], default=None)        # baseline: first M15 trigger, no other condition
    for rule in ('v1', 'base'):
        if rule == 'v1':
            if not cands: continue
            t4, why = min(cands)
            a = first_after(ctl15[s], t4, t1); b = first_after(dow15[s], t4, t1)
            te = min([x for x in (a, b) if x is not None], default=None)
            if te is None: continue
            trig = 'M15調整TL' if te == a else 'M15ダウ転換'
        else:
            if base is None: continue
            te, why, trig = base, '', ''
        i = np.searchsorted(T15c, te, side='left')
        if i >= n - 2: continue
        i0 = np.searchsorted(T15c, t0, side='left')
        H = s * hi15 if s > 0 else -lo15; L = s * lo15 if s > 0 else -hi15; C = s * cl15
        en = C[i] + SPR; low = L[i0:i + 1].min(); R = en - low
        if R <= 0: continue
        j4 = np.searchsorted(H4c, te, side='right') - 1; a4 = A4[j4]
        late = E['bo'] >= 2; pbn = pullback_no(s, te); late2 = pbn >= 3
        ctl_based = rule == 'v1' and why in ('H4調整TL', 'H1調整TL')
        rm = (room(s, te, en) - en) / R
        w = slice(i + 1, min(n, i + 1 + 960)); mfe = (H[w].max() - en); mae = (en - L[w].min())
        hit3 = np.argmax(H[w] >= en + 3 * R) if (H[w] >= en + 3 * R).any() else 10 ** 9
        hitS = np.argmax(L[w] < low) if (L[w] < low).any() else 10 ** 9
        # managed: stop at pullback low, H4 swing-low trail after +1R, 20 days
        st = low; best = 0; ex = None; k = i + 1; kend = min(n - 1, i + 20 * 96); P4 = pivlo4[s]
        while k <= kend:
            if L[k] <= st: ex = st; break
            best = max(best, (H[k] - en) / R)
            if best >= 1:
                q = np.searchsorted(P4[:, 0], T15c[k], side='right') - 1
                if q >= 0 and st < P4[q, 1] < C[k]: st = P4[q, 1]
            k += 1
        if ex is None: ex = C[min(k, n - 1)]
        rows.append(dict(rule=rule, s=s, te=pd.Timestamp(te), i=i, i0=i0, en=en, low=low, P=E['P'], k=E['k'], why=why, trig=trig, bo=E['bo'], 押し回数H1=pbn,
                         late_ng=rule == 'v1' and (late or late2) and not ctl_based, room_R=rm,
                         R_pips=R * 1e4, R_atr4=R / a4, mfe_R=mfe / R, mae_R=mae / R, mfe_atr4=mfe / a4,
                         first3R=hit3 < hitS, Rm=(ex - en) / R))
X = pd.DataFrame(rows)
X['v1'] = (X.rule == 'v1') & ~X.late_ng & (X.room_R >= 3)
X['期'] = pd.cut(X.te.dt.year, [2002, 2007, 2012, 2018, 2027], labels=['03-07', '08-12', '13-18', '19-26'])
tj = server_to_jst_min(pd.DatetimeIndex(X.te)); AR = areas('EURUSD')
J = lambda d: int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp(d)]))[0])
for nm, w0, w1 in (('new', J('2021-12-01'), J('2026-12-31')), ('old', J('2016-01-01'), J('2017-12-31'))):
    A = [x for x in AR if w0 <= x['a'] <= w1]
    X['win_' + nm] = (tj >= w0) & (tj <= w1)
    X['ok_' + nm] = [any(x['s'] == ss and x['a'] - 2880 <= t <= x['b'] for x in A) for t, ss in zip(tj, X.s)]
X.to_pickle('dv1_trades.pkl')
yrs = (X.te.max() - X.te.min()).days / 365.25


def summ(Y, label):
    g = lambda Z: pd.Series({'回数': len(Z), '年': len(Z) / yrs * (1 if label != 'era' else 1), '3R先': Z.first3R.mean(),
                             'MFE中央R': Z.mfe_R.median(), 'MFE中央ATR4': Z.mfe_atr4.median(), '管理R': Z.Rm.mean(), '勝率': (Z.Rm > 0).mean()})
    return g(Y)


S = {'base(M15のみ)': X[X.rule == 'base'], 'v1 ④⑤のみ': X[X.rule == 'v1'], 'v1 +②': X[(X.rule == 'v1') & ~X.late_ng], 'v1 完成(②⑥)': X[X.v1]}
print(pd.DataFrame({k: summ(v, '') for k, v in S.items()}).T.round(2).to_string())
V = X[X.v1]
print('\nv1 by era\n', V.groupby('期', observed=False).agg(回数=('Rm', 'size'), 先3R=('first3R', 'mean'), 管理R=('Rm', 'mean'), 合計R=('Rm', 'sum')).round(2).to_string())
B = X[X.rule == 'base']
print('\nbase by era\n', B.groupby('期', observed=False).agg(回数=('Rm', 'size'), 先3R=('first3R', 'mean'), 管理R=('Rm', 'mean')).round(2).to_string())
for nm in ('new', 'old'):
    print(nm, 'precision base', round(B[B['win_' + nm]]['ok_' + nm].mean() * 100), '% n', B['win_' + nm].sum(),
          '| v1', round(V[V['win_' + nm]]['ok_' + nm].mean() * 100), '% n', V['win_' + nm].sum())
print('\nv1 by wave (bo)\n', V.groupby(V.bo.clip(upper=3)).agg(回数=('Rm', 'size'), 先3R=('first3R', 'mean'), 管理R=('Rm', 'mean')).round(2).to_string())
print('\nv1 by ④\n', V.groupby('why').agg(回数=('Rm', 'size'), 先3R=('first3R', 'mean'), 管理R=('Rm', 'mean')).round(2).to_string())
print('\nv1 by ⑤\n', V.groupby('trig').agg(回数=('Rm', 'size'), 先3R=('first3R', 'mean'), 管理R=('Rm', 'mean')).round(2).to_string())
