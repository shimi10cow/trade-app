"""Does the previous day's POC (tick-volume profile from M15) hold better than PP / mid / a random level?  EURUSD, 2021-12 ->.
Day = broker day. Touch: the first M15 bar on the next day whose range contains the level, when the day opened >= GAP away.
After the touch: bounce = price goes R away on the side it came from before going R through the level (within 16 bars)."""
import numpy as np, pandas as pd, sys
import os; SP = os.environ.get('REVIEW_SP', '.')
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'; PIP = 0.01 if sym.endswith('JPY') else 0.0001
xs = []
for f in (f'{SP}/xmbars/{sym}_M15.csv.gz', f'{SP}/bb/{sym}_M15.csv.gz'):
    m = pd.read_csv(f); m.columns = ['t', 'o', 'h', 'l', 'c', 'v']; m['t'] = pd.to_datetime(m.t); xs.append(m)
m = pd.concat(xs).drop_duplicates('t', keep='last').sort_values('t'); m = m[m.t >= '2021-11-01'].reset_index(drop=True)
m['d'] = m.t.dt.normalize()
days = [g for _, g in m.groupby('d') if len(g) >= 40]
rng = np.random.default_rng(1)

def poc(g, bin_=PIP):
    lo, hi = g.l.min(), g.h.max(); nb = int(round((hi - lo) / bin_)) + 1; vol = np.zeros(nb)
    for l, h, v in zip(g.l.values, g.h.values, g.v.values):
        a, b = int((l - lo) / bin_), int((h - lo) / bin_); vol[a:b + 1] += v / (b - a + 1)
    k = np.convolve(vol, np.ones(3) / 3, 'same').argmax(); return lo + k * bin_

def react(g, lev, GAP, R, N=16):
    o = g.o.values[0]
    if abs(o - lev) < GAP: return None
    side = 1 if o > lev else -1                      # 1: comes down to it (support), -1: comes up (resistance)
    H, L, C = g.h.values, g.l.values, g.c.values
    idx = np.where((L <= lev) & (H >= lev))[0]
    if not len(idx): return 'none'
    i = idx[0]
    for j in range(i, min(len(g), i + 1 + N)):
        up = H[j] >= lev + R; dn = L[j] <= lev - R
        if j == i:                                    # the touch bar itself: only the far side counts as a break
            if (side == 1 and dn) or (side == -1 and up): return 'break'
            continue
        good = up if side == 1 else dn; bad = dn if side == 1 else up
        if good and bad: return 'amb'
        if good: return 'bounce'
        if bad: return 'break'
    return 'flat'

rows = []
for a, b in zip(days[:-1], days[1:]):
    H, L, C = a.h.max(), a.l.min(), a.c.values[-1]; atr = H - L
    lv = {'POC': poc(a), 'PP': (H + L + C) / 3, 'mid': (H + L) / 2}
    for k in range(5): lv[f'rnd{k}'] = rng.uniform(L, H)
    for name, lev in lv.items():
        for R in (10, 20):
            r = react(b, lev, 5 * PIP, R * PIP); rows.append((str(a.d.iloc[0])[:4], name.rstrip('01234') if name.startswith('rnd') else name, R, r))
df = pd.DataFrame(rows, columns=['y', 'lev', 'R', 'r']).dropna()
def summ(x):
    n = len(x); t = (x.r != 'none').sum(); bo = (x.r == 'bounce').sum(); br = (x.r == 'break').sum()
    return pd.Series({'days': n, 'touch%': 100 * t / n, 'bounce': bo, 'break': br, 'bounce%': 100 * bo / max(1, bo + br)})
print(sym, len(days), 'days', str(days[0].d.iloc[0])[:10], '->', str(days[-1].d.iloc[0])[:10])
print(df.groupby(['R', 'lev']).apply(summ).round(1).to_string())
print('\nbounce% by year (R=10)')
print(df[df.R == 10].groupby(['lev', 'y']).apply(lambda x: summ(x)['bounce%']).unstack().round(1).to_string())
