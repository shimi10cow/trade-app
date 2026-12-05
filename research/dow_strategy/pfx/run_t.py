"""P (nt.py, current rules) on FX pairs, trades from 2021-10-20 (5 years), with entry features for added conditions."""
import sys, zipfile, io, bisect, pickle
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path('/home/user/trade-app'); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'research'))
from mt5_ea.live.core import Frames
from mt5_ea.live.eas import nt, rt as RT, h4lines as H4L
from mt5_ea.live.eas.wave import axis_filter
import run_p, run_old, run_anc
from mt5_ea.live.eas.j2 import h4_legs
OUT = Path(__file__).parent
ZIP = {'GBPUSD': ROOT/'GBPUSD2003.M5.zip', 'AUDUSD': ROOT/'research/data/AUDUSD2003.M5.zip', 'EURJPY': ROOT/'EURJPY2003.M5.zip',
       'GBPJPY': ROOT/'research/datasets/raw/new/GBPJPY2003.M5.zip', 'AUDJPY': ROOT/'research/data/AUDJPY2003.M5.zip',
       'CADJPY': ROOT/'CADJPY2003.M5.zip', 'CHFJPY': ROOT/'CHFJPY2003.M5.zip', 'USDCAD': ROOT/'USDCAD2003.M5.zip',
       'USDCHF': ROOT/'USDCHF2003.M5.zip'}
PIPS = {'GBPUSD': 1.5, 'AUDUSD': 1.5, 'EURJPY': 1.5, 'GBPJPY': 3.3, 'AUDJPY': 1.5, 'CADJPY': 2.5, 'CHFJPY': 1.5, 'USDCAD': 2.5, 'USDCHF': 2.0,
        'EURUSD': 1.2, 'USDJPY': 1.5}
START = '2021-10-20'

def load(sym):
    return MOD.load(sym)

def _unused(sym):
    if sym in ('EURUSD', 'USDJPY'):
        d = pd.read_csv(ROOT/f'research/datasets/raw/m5/{sym}_M5.csv.gz')
        d.columns = [c.lower() for c in d.columns]
        tc = [c for c in d.columns if 'time' in c or 'date' in c][0]
        d = d.rename(columns={tc: 't', 'open': 'o', 'high': 'h', 'low': 'l', 'close': 'c'})
        d['t'] = pd.to_datetime(d.t)
    else:
        z = zipfile.ZipFile(ZIP[sym]); d = pd.read_csv(z.open(z.namelist()[0]))
        d.columns = ['sym', 'd', 'tm', 'o', 'h', 'l', 'c', 'v']
        d['t'] = pd.to_datetime(d.d.astype(str) + d.tm.astype(str).str.zfill(4), format='%Y%m%d%H%M')
    d = d[d.t >= '2019-01-01']
    m = d.set_index('t')[['o', 'h', 'l', 'c']].resample('15min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last')).dropna().reset_index()
    if sym.endswith('JPY'):
        for z in 'ohlc': m[z] = m[z] / 100
    return m

def main(sym):
    m = load(sym)
    F = Frames(m, MOD.START)
    r = axis_filter(F, RT.run(F, 'T1t', sl_fn=H4L.near_skip(F)))
    tr = r['trades'].copy(); tr['t'] = pd.to_datetime(tr.t)
    tr['R'] = tr.R + 1.2e-4 / tr.risk - PIPS[sym] * 1e-4 / tr.risk
    shape = nt.h4_shape(m); log = {}
    for x in tr.itertuples():
        op_, sl_ = shape(x.t + pd.Timedelta(minutes=15), int(x.side)); log[(x.t, int(x.side))] = dict(op=op_, sl4=sl_)
    legs = h4_legs(F)
    # daily bars
    d1 = m.set_index('t').resample('1D').agg(dict(c='last')).dropna(); d1['s75'] = d1.c.rolling(75).mean(); d1['s20'] = d1.c.rolling(20).mean()
    d1['cl'] = d1.index + pd.Timedelta(days=1)
    h4 = F.h4; a4 = (h4.h - h4.l).rolling(14).mean().to_numpy(); s75_4 = h4.c.rolling(75).mean().to_numpy(); c4 = h4.c.to_numpy()
    rows = []
    for x in tr.itertuples():
        te = x.t + pd.Timedelta(minutes=15); s = int(x.side); dname = 'up' if s == 1 else 'down'
        k4 = bisect.bisect_right(F.C4, te) - 1; k1 = bisect.bisect_right(F.C1, te) - 1
        kd = d1.cl.searchsorted(te, side='right') - 1
        lg = log.get((x.t, s), {})
        rows.append(dict(
            h4maj=int(F.R4['bars'][k4][0] == dname), h4prov=int(F.R4['prov_bars'][k4][0] == dname), leg=legs(te, s),
            h1maj=int(F.R1['bars'][k1][0] == dname),
            d75side=int((d1.c.iat[kd] - d1.s75.iat[kd]) * s > 0), d75slope=int((d1.s75.iat[kd] - d1.s75.iat[kd - 10]) * s > 0),
            d2075=int((d1.s20.iat[kd] - d1.s75.iat[kd]) * s > 0),
            sl4=lg.get('sl4', np.nan), op=lg.get('op', np.nan), stretch=(c4[k4] - s75_4[k4]) * s / a4[k4]))
    f = pd.concat([tr.reset_index(drop=True), pd.DataFrame(rows)], axis=1); f['sym'] = sym
    f.to_pickle(OUT / f't{TAG}_{sym}.pkl')
    print(sym, len(f), f'{f.R.sum():+.1f}R', f'{f.R.mean():+.3f}', flush=True)

if __name__ == '__main__':
    TAG = sys.argv[1]; MOD = {'p': run_p, 'old': run_old, 'anc': run_anc}[TAG]
    for s in sys.argv[2:]:
        main(s)
