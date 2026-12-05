"""Location features (D@ idea) for P trades: which H4/D1 lines the pullback touched, D@ H4 protected band (>=2 swings), D@ score."""
import sys, bisect, pickle
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path('/home/user/trade-app'); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'research'))
from mt5_ea.live.core import Frames
from mt5_ea.live.eas import dsc
from env_recognition import dow_trend
from env_recognition.pivots import atr
import run_p, run_old, run_anc
OUT = Path(__file__).parent

def lvl_types(F):
    h4 = F.h4; C4 = pd.Series(pd.to_datetime(h4.t) + pd.Timedelta('4h')); A4 = atr(h4); b4 = F.R4['bars']
    d1 = h4.set_index('t').resample('1D').agg(dict(o='first', h='max', l='min', c='last')).dropna().reset_index()
    d1 = d1[d1.t.dt.dayofweek < 5].reset_index(drop=True)
    RD = dow_trend.run(d1, 'D1'); CD = pd.Series(pd.to_datetime(d1.t) + pd.Timedelta('1D'))
    h1 = F.h1; C1 = pd.Series(pd.to_datetime(h1.t) + pd.Timedelta('1h'))
    c1, hi1, lo1 = h1.c.to_numpy(), h1.h.to_numpy(), h1.l.to_numpy()
    rev = [x for x in F.R4['events'] if x.get('machine') == 'major' and x['action'] == 'REVERSAL']; revk = [x['idx'] for x in rev]
    sw = {k: sorted((x['available_idx'], x['price']) for x in F.R4['pivot_events'] if x['action'] == 'confirm' and x['kind'] == k) for k in ('hi', 'lo')}
    swk = {k: [a for a, _ in v] for k, v in sw.items()}
    swd = {k: sorted((x['available_idx'], x['price']) for x in RD['pivot_events'] if x['action'] == 'confirm' and x['kind'] == k) for k in ('hi', 'lo')}
    swdk = {k: [a for a, _ in v] for k, v in swd.items()}
    def f(te, s):
        want = 'up' if s == 1 else 'down'
        k4 = int(C4.searchsorted(te, side='right')) - 1; kd = int(CD.searchsorted(te, side='right')) - 1; k1 = int(C1.searchsorted(te, side='right')) - 1
        a = A4[k4]; lv = []
        if b4[k4][0] == want and b4[k4][1] is not None: lv.append(('fort', b4[k4][1]))
        j = bisect.bisect_right(revk, k4) - 1
        if j >= 0 and rev[j]['to'] == want: lv.append(('exit', rev[j]['broken_price']))
        kk = 'lo' if s == 1 else 'hi'; q = bisect.bisect_right(swk[kk], k4)
        lv += [('h4sw', p) for _, p in sw[kk][max(0, q - 3):q]]
        q = bisect.bisect_right(swdk[kk], kd)
        lv += [('d1sw', p) for _, p in swd[kk][max(0, q - 3):q]]
        lo24 = lo1[k1 - 23:k1 + 1].min(); hi24 = hi1[k1 - 23:k1 + 1].max()
        out = {}
        for nm, L in lv:
            h = (L - 0.3 * a <= lo24 <= L + 0.5 * a and c1[k1] > L) if s == 1 else (L + 0.3 * a >= hi24 >= L - 0.5 * a and c1[k1] < L)
            out[nm] = out.get(nm, False) or bool(h)
        return out, lo24, hi24, a
    return f

def main(sym, mod, tag):
    m = mod.load(sym); F = Frames(m, mod.START)
    tr = pd.read_pickle(OUT / f'{tag}_{sym}.pkl')
    lt = lvl_types(F); cx = dsc._Ctx(F)
    LV, dead = dsc._levels(cx, False); P4 = cx.raw['H4']
    rows = []
    for x in tr.itertuples():
        te = pd.Timestamp(x.t) + pd.Timedelta(minutes=15); s = int(x.side); t64 = np.datetime64(te)
        hits, lo24, hi24, a = lt(te, s)
        # D@ levels: alive H4 protected levels (major/prov) of our kind, touched by the pullback, with >=2 H4 swings within 0.25 ATR in 90 days
        kd = 'lo' if s == 1 else 'hi'; ext = lo24 if s == 1 else hi24; band = 0; born = None
        for (ct, k, p, *_), dd in zip(LV, dead):
            if k != kd or ct > t64 or dd <= t64 or ct < t64 - np.timedelta64(365, 'D'): continue
            if not ((p - 0.3 * a <= ext <= p + 0.6 * a) if s == 1 else (p + 0.3 * a >= ext >= p - 0.6 * a)): continue
            mm = (P4[3] >= t64 - np.timedelta64(90, 'D')) & (P4[0] <= t64)
            n = int((np.abs(P4[2][mm] - p) <= 0.25 * a).sum()); 
            if n > band: band, born = n, ct
        sc = np.nan
        try:
            r = dict(side=s, t=te, entry=x.entry, st0=x.sl0, lvl_born=born if born is not None else t64 - np.timedelta64(10, 'D'),
                     risk_atr=x.risk / a, ma=0, m15line=0, risk_ahead=0)
            o = dsc._score(cx, r); sc = o['score']; o.pop('score')
        except Exception as e:
            o = {}
        rows.append(dict(fort=hits.get('fort', False), gate=hits.get('exit', False), h4sw=hits.get('h4sw', False), d1sw=hits.get('d1sw', False),
                         dband=band, dscore=sc, **{k: v for k, v in o.items()}))
    f = pd.concat([tr.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
    f.to_pickle(OUT / f'{tag}L_{sym}.pkl'); print(tag, sym, len(f), flush=True)

if __name__ == '__main__':
    tag = sys.argv[1]; mod = {'p': run_p, 'old': run_old, 'anc': run_anc}[tag]
    for s in sys.argv[2:]: main(s, mod, tag)
