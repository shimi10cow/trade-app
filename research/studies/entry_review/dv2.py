"""Discretion EA v2: v1 candidates (H4 trend, pullback end 4, M15 trigger 5) + the features that v1 left out, judged WITHOUT a stop:
how far price runs from the entry (MFE) and against it (MAE) in ATR(H4) over 5 / 10 days.
Features (buy; sell mirrored; all causal = known at the entry bar):
  wave      H4 breakouts since the H4 turn (0 = buying for wave 3)
  late      v1 lateness rule failed (wave 5+ or H1 3rd+ pullback without a correction-TL end)
  pTL       H4 propulsion TL (DISCRETIONARY_RULES 9): alive / alive+touched (pullback low within 1 ATR4) / newest line broken / none
  d1, w1    daily / weekly major Dow vs trade side: same / opp / none
  over      daily overextended: daily breakouts >= 2 in this daily trend and no 38% retrace of the whole daily wave since its last high
  range     daily Dow reversed 2+ times in the last 120 days
  gate      pullback low within 0.5 ATR4 of the H4 gateway (level broken by the H4 turn), 1st or 2nd return, not closed through
  line2     pullback low within 0.3 ATR4 of an H4 level made by 2+ H4 swings (0.25 ATR4, 90 days)
python3 dv2.py (after dv1.py)"""
import sys, pickle, itertools, numpy as np, pandas as pd
SP = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
sys.path.insert(0, '/home/user/trade-app'); sys.path.insert(0, SP)
from research.env_recognition import pivots as PV, dow_trend as DT
from rvlib import areas, server_to_jst_min

m = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
H4 = m.resample('4h').agg(agg).dropna(); D1 = m.resample('1D').agg(agg).dropna(); D1 = D1[D1.index.dayofweek < 5]
W1 = m.resample('W-FRI').agg(agg).dropna()
H4c = (H4.index + pd.Timedelta(hours=4)).values; D1c = (D1.index + pd.Timedelta(days=1)).values; W1c = (W1.index + pd.Timedelta(days=1)).values
T15c = (m.index + pd.Timedelta(minutes=15)).values; n = len(m)
def atr(X, p=14):
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); return tr.rolling(p).mean().values
A4 = atr(H4)
X = pd.read_pickle('dv1_trades.pkl'); X = X[X.rule == 'v1'].reset_index(drop=True)
DW = pickle.load(open('dv1_dow.pkl', 'rb')); ev4 = DW['H4']['ev']; maj4 = DW['H4']['maj']
TV = {None: 0, 'up': 1, 'down': -1}

# ---------- daily / weekly Dow ----------
def dow_info(df):
    r = DT.run(df, None); maj = np.array([TV[t] for t, _ in r['bars']])
    ev = [e for e in r['events'] if e['machine'] == 'major']
    return maj, ev
majD, evD = dow_info(D1); majW, _ = dow_info(W1)
revD = np.array([e['idx'] for e in evD if e['action'] == 'REVERSAL'])
# daily epoch info per bar: breakouts since the turn, origin price
boD = np.zeros(len(D1), int); orgD = np.full(len(D1), np.nan); bo = 0; org = np.nan; k = 0
evs = sorted(evD, key=lambda e: e['idx'])
for j in range(len(D1)):
    while k < len(evs) and evs[k]['idx'] == j:
        e = evs[k]
        if e['action'] in ('REVERSAL', 'init_up', 'init_down') or e['action'].startswith('init'): bo = 0
        if e['action'] in ('reversal_protect', 'reversal_protect_raw', 'init_up', 'init_down'): org = e['price'] if 'price' in e else e.get('prot_price')
        if e['action'] == 'BREAKOUT': bo += 1
        k += 1
    boD[j] = bo; orgD[j] = org

# ---------- pivots ----------
p4 = PV.pivot_events(H4, 'H4')
def piv_list(evs, kind):
    last = {}
    for e in evs:
        if e['kind'] == kind: last[e['id']] = e
    return sorted([(e['available_idx'], e['idx'], e['price']) for e in last.values()], key=lambda x: x[1])
P4 = {'hi': piv_list(p4, 'hi'), 'lo': piv_list(p4, 'lo')}

def prop_tl(s, j4, lowp):
    """H4 propulsion TL (DISCRETIONARY_RULES 9). returns 'touch' / 'alive' / 'broken' / 'none'"""
    kind = 'lo' if s > 0 else 'hi'
    L = [(ix, s * p) for av, ix, p in P4[kind] if av <= j4 and ix >= j4 - 360]
    if len(L) < 2: return 'none'
    Hs = s * H4.h.values if s > 0 else -H4.l.values; Ls = s * H4.l.values if s > 0 else -H4.h.values; Cs = s * H4.c.values
    best = None; newest_broken = False; newest_p2 = -1
    for (a, pa), (b, pb) in itertools.combinations(L[-8:], 2):
        if b - a < 12: continue
        sl = (pb - pa) / (b - a)
        if sl * 6 < 0.2 * A4[j4]: continue                              # >= 0.2 ATR4 per day
        top = Hs[a:b + 1].max()
        if not (Hs[b + 1:j4 + 1] > top).any(): continue                  # rebounded and made a higher high after point 2
        line = lambda x: pa + sl * (x - a)
        xs = np.arange(b + 1, j4 + 1)
        broken = (Cs[xs] < line(xs) - 0.3 * A4[j4]).any() if len(xs) else False
        if b > newest_p2: newest_p2, newest_broken = b, broken
        if broken: continue
        touches = sum(abs(p - line(ix)) <= 0.3 * A4[j4] for ix, p in L if ix >= a)
        key = (touches, b)
        if best is None or key > best[0]: best = (key, line(j4))
    if best is None: return 'broken' if newest_broken else 'none'
    return 'touch' if abs(lowp - best[1]) <= 1.0 * A4[j4] else 'alive'

# gateways: H4 major reversals
gates = {1: [], -1: []}
for e in ev4:
    if e['machine'] == 'major' and e['action'] == 'REVERSAL':
        gates[1 if e['to'] == 'up' else -1].append((e['idx'], e['broken_price']))

rows = []
for r in X.itertuples():
    s = r.s; te = r.te.to_datetime64()
    j4 = np.searchsorted(H4c, te, side='right') - 1; jd = np.searchsorted(D1c, te, side='right') - 1; jw = np.searchsorted(W1c, te, side='right') - 1
    a4 = A4[j4]; low = r.low                                     # side-adjusted pullback low
    Ls4 = s * H4.l.values if s > 0 else -H4.h.values; Hs4 = s * H4.h.values if s > 0 else -H4.l.values; Cs4 = s * H4.c.values
    f = {}
    f['pTL'] = prop_tl(s, j4, low)
    f['d1'] = 'same' if majD[jd] == s else ('opp' if majD[jd] == -s else 'none')
    f['w1'] = 'same' if majW[jw] == s else ('opp' if majW[jw] == -s else 'none')
    # overextended (daily)
    ov = False
    if majD[jd] == s and boD[jd] >= 2 and not np.isnan(orgD[jd]):
        cD = (s * D1.h.values if s > 0 else -D1.l.values)[:jd + 1]; lD = (s * D1.l.values if s > 0 else -D1.h.values)[:jd + 1]
        o = s * orgD[jd]; jm = int(np.argmax(cD[-250:])) + max(0, jd + 1 - 250); top = cD[jm]
        retr = (top - lD[jm:].min()) / (top - o) if top > o else 1
        ov = retr < 0.38
    f['over'] = ov
    f['range'] = int(((revD > jd - 120) & (revD <= jd)).sum()) >= 2
    # gateway
    g = [x for x in gates[s] if x[0] <= j4]
    gate = False
    if g:
        gi, gp = g[-1]; G = s * gp
        if (maj4[gi:j4 + 1] == s).all():     # still the same H4 trend
            seg = Ls4[gi + 1:j4 + 1]; away = False; rets = 0
            for v in seg:
                if v > G + 1.0 * a4: away = True
                elif away and v <= G + 0.3 * a4: rets += 1; away = False
            closed_through = (Cs4[gi + 1:j4 + 1] < G - 0.3 * a4).any()
            gate = (abs(low - G) <= 0.5 * a4) and rets <= 2 and not closed_through
    f['gate'] = gate
    # 2-touch H4 level (any H4 swing, 90 days)
    lv = [s * p for kk in ('hi', 'lo') for av, ix, p in P4[kk] if av <= j4 and ix >= j4 - 540]
    lv = np.array(lv); near = lv[np.abs(lv - low) <= 0.3 * a4] if len(lv) else lv
    f['line2'] = False
    for v in near:
        if (np.abs(lv - v) <= 0.25 * a4).sum() >= 2: f['line2'] = True; break
    # run from entry, no stop
    Hs = m.h.values if s > 0 else -m.l.values; Ls = m.l.values if s > 0 else -m.h.values
    for d, w in ((5, 480), (10, 960)):
        seg = slice(r.i + 1, min(n, r.i + 1 + w))
        f[f'mfe{d}'] = (Hs[seg].max() - r.en) / a4; f[f'mae{d}'] = (r.en - Ls[seg].min()) / a4
    seg = slice(r.i + 1, min(n, r.i + 1 + 960)); up2 = np.argmax(Hs[seg] >= r.en + 2 * a4) if (Hs[seg] >= r.en + 2 * a4).any() else 10 ** 9
    dn1 = np.argmax(Ls[seg] <= r.en - 1 * a4) if (Ls[seg] <= r.en - 1 * a4).any() else 10 ** 9
    f['先2ATR'] = up2 < dn1
    rows.append(f)
X = pd.concat([X, pd.DataFrame(rows)], axis=1)
X['差5'] = X.mfe5 - X.mae5; X['差10'] = X.mfe10 - X.mae10
X['half'] = np.where(X.te.dt.year <= 2014, '前03-14', '後15-26')
X['wave'] = X.bo.clip(upper=2).map({0: '0(3波狙い)', 1: '1(5波狙い)', 2: '2+'})
X.to_pickle('dv2_trades.pkl')

def st(Z):
    return pd.Series({'回数': len(Z), '伸び5日': Z.mfe5.median(), '逆行5日': Z.mae5.median(), '差5日': Z.差5.mean(), '差10日': Z.差10.mean(), '先2ATR': Z.先2ATR.mean()})
print('全候補', st(X).round(2).to_dict())
for col in ('wave', 'late', 'pTL', 'd1', 'w1', 'over', 'range', 'gate', 'line2', 'why', 'trig'):
    t = X.groupby([col, 'half']).apply(st).unstack('half')[['回数', '差10日', '先2ATR']].round(2)
    print('\n==', col); print(t.to_string())
