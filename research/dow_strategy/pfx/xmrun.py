"""T / A on XM index data (data/index-bars branch, broker time M15 from 2016-10-27), vs the research US30 file (user 2026-12-17)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import numpy as np, pandas as pd, ts7, tq, aq
from mt5_ea.live.core import Frames, LOG_SYMBOLS
from mt5_ea.live.env import Env
from mt5_ea.live.eas.h4gate import gate
from mt5_ea.live.eas.pgate import gate as pgate
XM = Path(__file__).parent.parent / 'xmbars'; START = '2017-08-01'
OUT = Path(__file__).parent / 'xm'; OUT.mkdir(exist_ok=True)
COST = dict(US30=1.5, US500=1.5, US100=1.5, JP225=2.0)
def load(sym, src):
    if src == 'xm':
        d = pd.read_csv(XM / f'{sym}_M15.csv.gz').rename(columns=dict(time='t', open='o', high='h', low='l', close='c')); d['t'] = pd.to_datetime(d.t)
        d = d[d.t >= '2016-10-27'][['t', 'o', 'h', 'l', 'c']]
        for z in 'ohlc': d[z] = np.round(np.log(d[z]), 6)
        return d.reset_index(drop=True)
    m = ts7.LOADERS['p'].load(sym); return m[m.t >= '2016-10-27'].reset_index(drop=True)
V = {'T': tq.V['T'], 'Topen': tq.V['Topen'], 'Tband': tq.V['Tband'],
     'T@US30式': lambda F, e: pgate(gate(lambda F, env: tq.eng(F, env, kind='T'), 'open'), 'band')(F, e),
     'A': aq.V['base'], 'A15': aq.V['act15']}
def main(sym, src):
    m = load(sym, src); F = Frames(m, START); env = Env(F.m15_all); rows = []
    for v, fn in V.items():
        tr = pd.DataFrame(fn(F, env)['trades'])
        if not len(tr): print(sym, src, v, 0, flush=True); continue
        tr = tr[pd.to_datetime(tr.t) >= START]
        R = tr.side * (tr.exit - tr.entry) / tr.risk - COST[sym] * 1e-4 / tr.risk
        rows.append(pd.DataFrame(dict(sym=sym, src=src, v=v, t=pd.to_datetime(tr.t).values, side=tr.side.values, R=R.values)))
        print(sym, src, v, len(tr), f'{R.mean():+.3f}', flush=True)
    pd.concat(rows).to_pickle(OUT / f'{sym}_{src}.pkl')
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
