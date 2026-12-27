"""Discretion EA v2 cases A / B on any symbol (broker M15 bars in scratchpad/bb).  Same rules as dv1.py + dv2.py, nothing re-tuned:
candidates = H4 major Dow trend -> H4 pullback (H4 swing high confirmed/relocated) -> pullback end (H4 CTL / H1 CTL / H1 provisional Dow turn)
-> first M15 trigger (M15 CTL break / M15 provisional Dow turn); v1 lateness rule.
A = H4 propulsion TL alive (DISCRETIONARY_RULES 9) and not a daily range (daily Dow reversed < 2 times in 120 days).  B = A + weekly Dow same side.
Outcome without a stop: 10-day MFE - MAE in ATR(H4).    python3 dvx.py SYM [start]   -> dvx_SYM.pkl"""
import sys, itertools, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/trade-app')
from research.env_recognition import pivots as PV, dow_trend as DT
SP = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
SYM = sys.argv[1]; START = sys.argv[2] if len(sys.argv) > 2 else '2003-01-01'
d = pd.read_csv(f'{SP}/bb/{SYM}_M15.csv.gz', parse_dates=['time']).rename(columns={'time': 't', 'open': 'o', 'high': 'h', 'low': 'l', 'close': 'c'}).set_index('t')
dt = d.index.to_series().diff(); first15 = dt[dt == pd.Timedelta(minutes=15)].index[0]
m = d.loc[max(first15, pd.Timestamp(START)):, ['o', 'h', 'l', 'c']]
agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
H1 = m.resample('1h').agg(agg).dropna(); H4 = m.resample('4h').agg(agg).dropna()
D1 = m.resample('1D').agg(agg).dropna(); D1 = D1[D1.index.dayofweek < 5]; W1 = m.resample('W-FRI').agg(agg).dropna()
T15c = (m.index + pd.Timedelta(minutes=15)).values; H1c = (H1.index + pd.Timedelta(hours=1)).values
H4c = (H4.index + pd.Timedelta(hours=4)).values; D1c = (D1.index + pd.Timedelta(days=1)).values; W1c = (W1.index + pd.Timedelta(days=1)).values
n = len(m); TV = {None: 0, 'up': 1, 'down': -1}
def atr(X, p=14):
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); return tr.rolling(p).mean().values
A4 = atr(H4)

def run_chunks(df, chunk, warm=3000, keep_ev=False):
    nn = len(df); maj = np.zeros(nn, np.int8); prv = np.zeros(nn, np.int8); ev = []; s0 = 0
    while s0 < nn:
        a = max(0, s0 - warm); b = min(nn, s0 + chunk); r = DT.run(df.iloc[a:b], None)
        maj[s0:b] = np.array([TV[t] for t, _ in r['bars']], np.int8)[s0 - a:]
        prv[s0:b] = np.array([TV[t] for t, _ in r['prov_bars']], np.int8)[s0 - a:]
        if keep_ev:
            for e in r['all_events']:
                if e['machine'] in ('pivot', 'major') and s0 <= e['idx'] + a < b: x = dict(e); x['idx'] += a; ev.append(x)
        s0 = b
    return maj, prv, ev
maj4, _, ev4 = run_chunks(H4, 10 ** 9, keep_ev=True)
_, prv1, _ = run_chunks(H1, 30000); _, prv15, _ = run_chunks(m, 30000)
def dow_major(df):
    r = DT.run(df, None); return np.array([TV[t] for t, _ in r['bars']]), [e for e in r['events'] if e['machine'] == 'major']
majD, evD = dow_major(D1); majW, _ = dow_major(W1)
revD = np.array([e['idx'] for e in evD if e['action'] == 'REVERSAL'])

def ctl(X, s, N, k=2, depth=1.0):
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
ctl4 = {s: np.sort(H4c[ctl(H4, s, 40)]) for s in (1, -1)}
ctl1 = {s: np.sort(H1c[ctl(H1, s, 40)]) for s in (1, -1)}
ctl15 = {s: np.sort(T15c[ctl(m, s, 96)]) for s in (1, -1)}
def turns(prv, closes, s):
    x = prv == s; return np.sort(closes[x & ~np.r_[False, x[:-1]]])
dow1 = {s: turns(prv1, H1c, s) for s in (1, -1)}; dow15 = {s: turns(prv15, T15c, s) for s in (1, -1)}
def first_after(arr, t0, t1):
    k = np.searchsorted(arr, t0, side='left'); return arr[k] if k < len(arr) and arr[k] < t1 else None

ma20 = H1.c.rolling(20).mean().values; ma75 = H1.c.rolling(75).mean().values; p1 = PV.pivot_events(H1, 'H1'); gcx = {}
for s in (1, -1):
    pos = s * (ma20 - ma75) > 0; gcx[s] = (pos, np.where(pos & ~np.r_[False, pos[:-1]])[0])
plo = {1: np.array([(e['available_idx'], e['idx']) for e in p1 if e['action'] == 'confirm' and e['kind'] == 'lo']),
       -1: np.array([(e['available_idx'], e['idx']) for e in p1 if e['action'] == 'confirm' and e['kind'] == 'hi'])}
def pullback_no(s, tq):
    j = np.searchsorted(H1c, tq, side='right') - 1; pos, start = gcx[s]
    if j < 80 or not pos[j]: return 0
    g = start[np.searchsorted(start, j, side='right') - 1]; a = plo[s]; return int(((a[:, 0] <= j) & (a[:, 1] >= g)).sum()) + 1

p4 = PV.pivot_events(H4, 'H4')
def piv_list(evs, kind):
    last = {}
    for e in evs:
        if e['kind'] == kind: last[e['id']] = e
    return sorted([(e['available_idx'], e['idx'], e['price']) for e in last.values()], key=lambda x: x[1])
P4 = {'hi': piv_list(p4, 'hi'), 'lo': piv_list(p4, 'lo')}
def prop_tl(s, j4, lowp):
    kind = 'lo' if s > 0 else 'hi'
    L = [(ix, s * p) for av, ix, p in P4[kind] if av <= j4 and ix >= j4 - 360]
    if len(L) < 2: return 'none'
    Hs = H4.h.values if s > 0 else -H4.l.values; Cs = s * H4.c.values
    best = None; newest_broken = False; newest_p2 = -1
    for (a, pa), (b, pb) in itertools.combinations(L[-8:], 2):
        if b - a < 12: continue
        sl = (pb - pa) / (b - a)
        if sl * 6 < 0.2 * A4[j4]: continue
        if not (Hs[b + 1:j4 + 1] > Hs[a:b + 1].max()).any(): continue
        xs = np.arange(b + 1, j4 + 1); line = lambda x: pa + sl * (x - a)
        broken = (Cs[xs] < line(xs) - 0.3 * A4[j4]).any() if len(xs) else False
        if b > newest_p2: newest_p2, newest_broken = b, broken
        if broken: continue
        key = (sum(abs(p - line(ix)) <= 0.3 * A4[j4] for ix, p in L if ix >= a), b)
        if best is None or key > best[0]: best = (key, line(j4))
    if best is None: return 'broken' if newest_broken else 'none'
    return 'touch' if abs(lowp - best[1]) <= 1.0 * A4[j4] else 'alive'

eps = []
for s in (1, -1):
    kind = 'hi' if s > 0 else 'lo'; bo = 0; starts = []
    for e in ev4:
        if e['machine'] == 'major' and e['action'] in ('REVERSAL', 'init_up', 'init_down'): bo = 0
        if e['machine'] == 'major' and e['action'] == 'BREAKOUT': bo += 1
        if e['machine'] == 'pivot' and e['kind'] == kind and maj4[e['idx']] == s: starts.append((e['idx'], s * e['price'], bo))
    c4 = s * H4.c.values
    for q, (k, P, b) in enumerate(starts):
        end = starts[q + 1][0] if q + 1 < len(starts) else len(H4) - 1
        for j in range(k + 1, end + 1):
            if c4[j] > P or maj4[j] != s: end = j; break
        eps.append(dict(s=s, k=k, P=P, bo=b, t0=H4c[k], t1=H4c[end]))

rows = []
for E in eps:
    s, t0, t1 = E['s'], E['t0'], E['t1']
    cands = [(x, nm) for x, nm in ((first_after(ctl4[s], t0, t1), 'H4調整TL'), (first_after(ctl1[s], t0, t1), 'H1調整TL'),
                                   (first_after(dow1[s], t0, t1), 'H1ダウ転換')) if x is not None]
    if not cands: continue
    t4, why = min(cands)
    a = first_after(ctl15[s], t4, t1); b = first_after(dow15[s], t4, t1)
    te = min([x for x in (a, b) if x is not None], default=None)
    if te is None: continue
    i = np.searchsorted(T15c, te, side='left')
    if i >= n - 2 or i < 3000: continue
    i0 = np.searchsorted(T15c, t0, side='left')
    Hs = m.h.values if s > 0 else -m.l.values; Ls = m.l.values if s > 0 else -m.h.values; C = s * m.c.values
    en = C[i]; low = Ls[i0:i + 1].min()
    if en - low <= 0: continue
    if (E['bo'] >= 2 or pullback_no(s, te) >= 3) and why == 'H1ダウ転換': continue        # v1 lateness rule
    j4 = np.searchsorted(H4c, te, side='right') - 1; jd = np.searchsorted(D1c, te, side='right') - 1; jw = np.searchsorted(W1c, te, side='right') - 1
    a4 = A4[j4]; w = slice(i + 1, min(n, i + 961))
    rows.append(dict(sym=SYM, s=s, te=pd.Timestamp(te), bo=E['bo'], why=why, pTL=prop_tl(s, j4, low),
                     range=int(((revD > jd - 120) & (revD <= jd)).sum()) >= 2, w1=int(majW[jw]) * s, d1=int(majD[jd]) * s,
                     mfe10=(Hs[w].max() - en) / a4, mae10=(en - Ls[w].min()) / a4))
X = pd.DataFrame(rows); X['差10'] = X.mfe10 - X.mae10
X['A'] = X.pTL.isin(['alive', 'touch']) & ~X.range; X['B'] = X.A & (X.w1 == 1)
X.to_pickle(f'dvx_{SYM}.pkl')
print(SYM, X.te.min().date(), len(X), 'all', round(X.差10.mean(), 2), 'A', int(X.A.sum()), round(X[X.A].差10.mean(), 2), 'B', int(X.B.sum()), round(X[X.B].差10.mean(), 2))
