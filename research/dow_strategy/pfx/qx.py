"""Q (current rules, no change) on every XM symbol not used yet (user 2026-12-18). XM M15 only (data/broker-bars, data/index-bars),
from the first month with dense M15 bars; trades from 9 months later. 'gold' = Q.run gold setting + run_max 3; 'fx' = Q.run_fx (AUDJPY)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import numpy as np, pandas as pd
from mt5_ea.live.core import Frames
from mt5_ea.live.env import Env
from mt5_ea.live.eas import q as Q
XM = Path(__file__).parent.parent / 'xmbars'; OUT = Path(__file__).parent / 'qx'; OUT.mkdir(exist_ok=True)
FX = 'AUDCAD AUDCHF AUDNZD AUDUSD CADCHF CADJPY CHFJPY EURAUD EURCAD EURCHF EURGBP EURJPY EURNZD EURUSD GBPAUD GBPCAD GBPCHF GBPJPY GBPNZD GBPUSD NZDCAD NZDCHF NZDJPY NZDUSD USDCAD USDCHF USDJPY'.split()
PIPS = dict(EURUSD=1.2, USDJPY=1.5, GBPUSD=1.5, AUDUSD=1.5, USDCAD=2.5, USDCHF=2.0, NZDUSD=2.0, EURJPY=1.5, GBPJPY=3.3, AUDJPY=1.5,
            CADJPY=2.5, CHFJPY=2.5, NZDJPY=2.5, EURGBP=2.0, EURCHF=2.5, EURAUD=3.0, EURCAD=3.0, EURNZD=4.0, GBPAUD=4.0, GBPCAD=4.0,
            GBPCHF=4.0, GBPNZD=5.0, AUDCAD=3.0, AUDCHF=3.0, AUDNZD=3.0, NZDCAD=3.5, NZDCHF=3.5, CADCHF=3.0)
FRAC = dict(US30=1.5e-4, US500=1.5e-4, US100=1.5e-4, JP225=2e-4, GER40=2e-4, UK100=2e-4, EU50=2e-4, FRA40=2e-4, AUS200=3e-4, HK50=3e-4,
            US2000=3e-4, US400=3e-4, USFANG=3e-4, NETH25=3e-4, SWI20=3e-4, IT40=3e-4, CA60=3e-4, ChinaH=3e-4, SA40=3e-4, GerMid50=3e-4,
            GerTech30=3e-4, OIL=4e-4, BRENT=4e-4, NGAS=8e-3)
def load(sym):
    d = pd.read_csv(XM / f'{sym}_M15.csv.gz').rename(columns=dict(time='t', open='o', high='h', low='l', close='c')); d['t'] = pd.to_datetime(d.t)
    mo = d.groupby(d.t.dt.to_period('M')).size(); dense = mo[mo > 1200].index
    if not len(dense): return None, None
    d = d[d.t >= max(dense[0].to_timestamp(), pd.Timestamp('2006-04-01'))][['t', 'o', 'h', 'l', 'c']].reset_index(drop=True)
    if sym in FX:
        if sym.endswith('JPY'):
            for z in 'ohlc': d[z] = d[z] / 100
        cost = PIPS[sym] * 1e-4
    else:
        for z in 'ohlc': d[z] = np.round(np.log(d[z]), 6)
        cost = FRAC[sym]
    return d, cost
WIN = [('2004-01-01', '2006-10-20', '2016-10-20'), ('2014-01-01', '2016-10-20', '2021-10-20'), ('2017-01-01', '2021-10-20', '2099-01-01')]
def main(sym):
    M, cost = load(sym)
    if M is None or (M.t.iloc[-1] - M.t.iloc[0]).days < 4 * 365: print(sym, 'short', flush=True); return
    first = M.t.iloc[0] + pd.Timedelta(days=270); rows = []
    for lo, ts, te in WIN:
        ts = max(pd.Timestamp(ts), first); te = pd.Timestamp(te)
        if ts >= te or ts > M.t.iloc[-1]: continue
        m = M[(M.t >= max(pd.Timestamp(lo), M.t.iloc[0])) & (M.t < te)].reset_index(drop=True); F = Frames(m, ts)
        V = {'gold': lambda: Q.run(F, *Q.ADOPTED['XAUUSD'], run_max=3.0)}
        if sym in FX: V['fx'] = lambda: Q.run_fx(F, env=Env(F.m15_all))
        for v, fn in V.items():
            tr = pd.DataFrame(fn()['trades'])
            if not len(tr): continue
            tc = [c for c in ('t', 'time', 'entry_t') if c in tr][0]; tr = tr[pd.to_datetime(tr[tc]) >= ts]
            R = tr.side * (tr.exit - tr.entry) / tr.risk - cost / tr.risk
            rows.append(pd.DataFrame(dict(sym=sym, v=v, start=first, t=pd.to_datetime(tr[tc]).values, side=tr.side.values, R=R.values)))
            print(sym, v, ts.date(), len(tr), f'{R.mean():+.3f}', flush=True)
    if rows: pd.concat(rows).to_pickle(OUT / f'{sym}.pkl')
if __name__ == '__main__':
    for s in sys.argv[1:]: main(s)
