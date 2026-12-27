"""Diagnosis: for A/B signals (stop S1/S2, no trailing), how far does price go in R before the initial stop is hit (MFE), split in-area / outside."""
import numpy as np, pandas as pd
from rvlib import bars
from ctl_bt import SETUPS, SPREAD, atr
out = []
for sym in ('EURUSD', 'GBPUSD'):
    m = bars(sym); H1 = m.resample('1h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    a1 = atr(H1); a1.index = a1.index + pd.Timedelta(hours=1); A1 = a1.reindex(m.index + pd.Timedelta(minutes=15), method='ffill').values
    T15 = (m.index + pd.Timedelta(minutes=15)).values; H, L, C = m.h.values, m.l.values, m.c.values
    E = pd.read_pickle(f'{sym}_ctl.pkl'); E = E[(E.tf == 'M15') & E.in_win]
    for sn, f in SETUPS.items():
        for r in E[f(E)].itertuples():
            j = int(np.searchsorted(T15, np.datetime64(r.te))); s = r.s
            if j >= len(C) - 1 or T15[j] != np.datetime64(r.te): continue
            en = C[j] + s * SPREAD[sym]; ext = r.low if s > 0 else -r.low
            for st, buf in (('S1', .2), ('S2', 1.)):
                sl = ext - s * buf * A1[j]; R = s * (en - sl)
                if not R > 0: continue
                seg = slice(j + 1, min(len(C), j + 1 + 20 * 96)); hh, ll = H[seg], L[seg]
                hit = np.where((ll <= sl) if s > 0 else (hh >= sl))[0]; e = hit[0] if len(hit) else len(hh)
                fav = ((hh[:e].max() - en) / R if s > 0 else (en - ll[:e].min()) / R) if e > 0 else 0.0
                out.append(dict(sym=sym, setup=sn, stop=st, ok=r.ok, mfe=fav if e > 0 else 0, stopped=len(hit) > 0, bars_to_stop=e))
D = pd.DataFrame(out)
g = D.groupby(['sym', 'setup', 'stop', 'ok']).apply(lambda X: pd.Series({'回数': len(X), '損切り前に+1R': round((X.mfe >= 1).mean() * 100), '+2R': round((X.mfe >= 2).mean() * 100),
    '+3R': round((X.mfe >= 3).mean() * 100), '+5R': round((X.mfe >= 5).mean() * 100), '20日内に損切り%': round(X.stopped.mean() * 100), '+0.5R未満で損切り%': round(((X.mfe < .5) & X.stopped).mean() * 100)}))
pd.set_option('display.width', 250); print(g.to_string())
