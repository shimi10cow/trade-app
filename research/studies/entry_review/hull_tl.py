"""Auto trend-side TL like the user's: origin = lowest low (highest high) of the last L bars, line from it tangent to the later lows (no low below the line).
Known at bar t using closed bars up to t-1; tangent point must be >= 3 bars after origin and <= t-2.  hull_tl(X, L, side) -> (value at bar t's close time extrapolated, slope per bar, origin idx, tangent idx)"""
import numpy as np, pandas as pd
def hull_tl(X, L, s, min_gap=3):
    lo = X.l.values if s > 0 else -X.h.values; n = len(lo)
    val = np.full(n, np.nan); slope = np.full(n, np.nan); org = np.full(n, -1); tan = np.full(n, -1)
    for t in range(L, n):
        w0 = t - L; o = w0 + int(np.argmin(lo[w0:t]))          # origin among closed bars
        if t - 2 - o < min_gap: continue
        j = np.arange(o + min_gap, t - 1); k = (lo[j] - lo[o]) / (j - o); m = int(np.argmin(k))
        if k[m] <= 0: continue
        # tangent: also no bar between origin+1 .. origin+min_gap below the line
        slope[t] = k[m]; org[t] = o; tan[t] = j[m]; val[t] = lo[o] + k[m] * (t - o)   # line value at bar t (current, forming)
    if s < 0: val = -val; slope = -slope
    return val, slope, org, tan
def multi_tl(X, L, s, piv=3, min_gap=3):
    """All candidate trend-side TLs at bar t: from every pivot low (piv bars each side, confirmed) in the last L closed bars, tangent to the lows after it.
    Returns list per t of (value at t, slope per bar, origin idx, tangent idx), only rising (buy) / falling (sell) lines that price has not closed through."""
    lo = X.l.values if s > 0 else -X.h.values; cl = X.c.values if s > 0 else -X.c.values; n = len(lo)
    isp = np.zeros(n, bool)
    for i in range(piv, n - piv): isp[i] = lo[i] <= lo[i - piv:i + piv + 1].min()
    out = [[] for _ in range(n)]
    for t in range(L, n):
        for o in np.where(isp[t - L:t - piv])[0] + t - L:
            if t - 2 - o < min_gap: continue
            j = np.arange(o + min_gap, t - 1); k = (lo[j] - lo[o]) / (j - o); mi = int(np.argmin(k))
            if k[mi] <= 0: continue
            kk = k[mi]; jj = np.arange(o + 1, t); 
            if np.any(cl[jj] < lo[o] + kk * (jj - o) - 1e-12): continue   # closed through already (broken)
            v = lo[o] + kk * (t - o); out[t].append((v if s > 0 else -v, kk if s > 0 else -kk, o, j[mi]))
    return out
def multi_tl3(X, L, s, piv=3, min_gap=3, dep=1.0):
    """multi_tl, but only ESTABLISHED lines: after the 2nd point (tangent) price moved >= dep x ATR away from the line (closed bars),
    so a touch now is at least a 3rd point -- a line a trader could already have drawn before the touch."""
    T = multi_tl(X, L, s, piv, min_gap); far = (X.h.values if s > 0 else -X.l.values); at = X.atr.values
    out = [[] for _ in range(len(X))]
    for t, lines in enumerate(T):
        for v, k, o, j in lines:
            kk = k if s > 0 else -k; v0 = (v if s > 0 else -v) - kk * (t - o)          # line in 'lo' space: v0 + kk*(i-o)
            seg = np.arange(j + 1, t)
            if len(seg) and np.any((far[seg] - (v0 + kk * (seg - o))) >= dep * at[seg]): out[t].append((v, k, o, j))
    return out
