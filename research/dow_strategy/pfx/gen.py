"""Run several EAs (current rules + loosened variants) on FX pairs, last 5 years, with the common entry features."""
import sys, bisect, traceback
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path('/home/user/trade-app'); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'research'))
from mt5_ea.live.core import Frames
from mt5_ea.live.eas import tl as TL, c as C_, ca as CA, q as Q, s as S_, j2 as J2, l as L_, a as A_, rm as RM, dsc, nt
from mt5_ea.live.eas.j2 import h4_legs
import run_p
from feat_loc import lvl_types
OUT = Path(__file__).parent / 'gen'; OUT.mkdir(exist_ok=True)
EAS = {
    'DL': lambda F: TL.run_daily(F), 'DL_z1': lambda F: TL.run_daily(F, zone=1.0),
    'HL': lambda F: TL.run_h4(F), 'HL_ang3': lambda F: TL.run_h4(F, angle_max=3.0), 'HL_z2': lambda F: TL.run_h4(F, zone=2.0),
    'C': lambda F: C_.run(F, notri=True), 'C_tri': lambda F: C_.run(F, notri=False), 'C_str': lambda F: C_.run(F, strength=True, notri=True),
    'CA': lambda F: CA.run(F),
    'Q': lambda F: Q.run_fx(F),
    'S_both': lambda F: S_.run(F, 'ma', 'prov', 'both', 'mt5', 'h1a2'), 'S_ma': lambda F: S_.run(F, 'ma', 'ma', 'both', 'mt3', 'h1a2'),
    'J2': lambda F: J2.run(F, h1='h1major', weekly=False, late_legs=4, cutover=False),
    'L': lambda F: L_.run(F), 'A': lambda F: A_.run(F), 'RM': lambda F: RM.run(F),
}

def feats(F, m, tr, sym):
    legs = h4_legs(F); lt = lvl_types(F); cx = dsc._Ctx(F); shape = nt.h4_shape(m)
    LV, dead = dsc._levels(cx, False); P4 = cx.raw['H4']
    d1 = m.set_index('t').resample('1D').agg(dict(c='last')).dropna(); d1['s75'] = d1.c.rolling(75).mean(); d1['s20'] = d1.c.rolling(20).mean()
    d1['cl'] = d1.index + pd.Timedelta(days=1)
    h4 = F.h4; a4 = (h4.h - h4.l).rolling(14).mean().to_numpy(); s75_4 = h4.c.rolling(75).mean().to_numpy(); c4 = h4.c.to_numpy()
    h1 = F.h1; a1 = (h1.h - h1.l).rolling(14).mean().to_numpy(); c1 = h1.c.to_numpy()
    rows = []
    for x in tr.itertuples():
        te = pd.Timestamp(x.t) + pd.Timedelta(minutes=15); s = int(x.side); dn = 'up' if s == 1 else 'down'; t64 = np.datetime64(te)
        k4 = bisect.bisect_right(F.C4, te) - 1; k1 = bisect.bisect_right(F.C1, te) - 1; kd = d1.cl.searchsorted(te, side='right') - 1
        op, sl4 = shape(te, s); hits, lo24, hi24, a = lt(te, s)
        kd_ = 'lo' if s == 1 else 'hi'; ext = lo24 if s == 1 else hi24; band = 0; born = None
        for (ct, k, p, *_), dd in zip(LV, dead):
            if k != kd_ or ct > t64 or dd <= t64 or ct < t64 - np.timedelta64(365, 'D'): continue
            if not ((p - 0.3 * a <= ext <= p + 0.6 * a) if s == 1 else (p + 0.3 * a >= ext >= p - 0.6 * a)): continue
            mm = (P4[3] >= t64 - np.timedelta64(90, 'D')) & (P4[0] <= t64); n = int((np.abs(P4[2][mm] - p) <= 0.25 * a).sum())
            if n > band: band, born = n, ct
        try:
            o = dsc._score(cx, dict(side=s, t=te, entry=x.entry, st0=x.entry - s * x.risk, lvl_born=born if born is not None else t64 - np.timedelta64(10, 'D'),
                                     risk_atr=x.risk / a, ma=0, m15line=0, risk_ahead=0))
        except Exception:
            o = dict(score=np.nan, imp4=False, impd=False)
        run24 = (c1[k1] - c1[k1 - 24]) * s / a1[k1] if k1 >= 24 else np.nan
        rows.append(dict(h4maj=int(F.R4['bars'][k4][0] == dn), h4prov=int(F.R4['prov_bars'][k4][0] == dn), leg=legs(te, s),
                         h1maj=int(F.R1['bars'][k1][0] == dn), d75side=int((d1.c.iat[kd] - d1.s75.iat[kd]) * s > 0),
                         d75slope=int((d1.s75.iat[kd] - d1.s75.iat[kd - 10]) * s > 0), d2075=int((d1.s20.iat[kd] - d1.s75.iat[kd]) * s > 0),
                         sl4=sl4, op=op, stretch=(c4[k4] - s75_4[k4]) * s / a4[k4], run24=run24,
                         fort=hits.get('fort', False), gate=hits.get('exit', False), h4sw=hits.get('h4sw', False), d1sw=hits.get('d1sw', False),
                         dband=band, dscore=o.get('score', np.nan), imp4=o.get('imp4', False), impd=o.get('impd', False), risk_atr=x.risk / a))
    return pd.DataFrame(rows)

def main(sym, names):
    m = run_p.load(sym); F = Frames(m, run_p.START); cost = run_p.PIPS[sym] * 1e-4; F.COST = cost
    for nm in names:
        try:
            r = EAS[nm](F); tr = r['trades']
            if not isinstance(tr, pd.DataFrame) or not len(tr): print(sym, nm, 0, flush=True); continue
            tr = tr.copy(); tc = [c for c in ('t', 'time', 'entry_t') if c in tr][0]; tr['t'] = pd.to_datetime(tr[tc])
            tr = tr[tr.t >= run_p.START].reset_index(drop=True)
            tr['R'] = tr.side * (tr.exit - tr.entry) / tr.risk - cost / tr.risk
            f = pd.concat([tr[['t', 'side', 'entry', 'risk', 'exit', 'exit_t', 'R']].reset_index(drop=True), feats(F, m, tr, sym)], axis=1)
            f['sym'] = sym; f['ea'] = nm; f.to_pickle(OUT / f'{nm}_{sym}.pkl')
            print(sym, nm, len(f), f'{f.R.mean():+.2f}', flush=True)
        except Exception as e:
            print(sym, nm, 'ERR', repr(e)[:200], flush=True); traceback.print_exc()

if __name__ == '__main__':
    names = sys.argv[1].split(',')
    for s in sys.argv[2:]: main(s, names)
