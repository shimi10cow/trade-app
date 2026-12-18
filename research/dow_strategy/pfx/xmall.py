"""Every live EA on the research data vs the XM broker data (data/broker-bars, data/index-bars), same window (user 2026-12-18).
Both sources start at 2016-10-27 (XM index M15 start) and trades count from 2017-08-01."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import numpy as np, pandas as pd, ts7
from mt5_ea.live.core import Frames, LOG_SYMBOLS, DIV100_SYMBOLS
from mt5_ea.live.env import Env
from mt5_ea.live.registry import BY_KEY
XM = Path(__file__).parent.parent / 'xmbars'; LO, START = '2017-01-03', '2017-08-01'
OUT = Path(__file__).parent / 'xmall'; OUT.mkdir(exist_ok=True)
NAME = dict(XAUUSD='GOLD', XAGUSD='SILVER')
KEYS = [k for k in open(Path(__file__).parent / 'live_keys.txt').read().split()]
def load(sym, src):
    if src == 'xm':
        d = pd.read_csv(XM / f'{NAME.get(sym, sym)}_M15.csv.gz').rename(columns=dict(time='t', open='o', high='h', low='l', close='c'))
        d['t'] = pd.to_datetime(d.t); d = d[d.t >= LO][['t', 'o', 'h', 'l', 'c']].reset_index(drop=True)
        for z in 'ohlc':
            d[z] = np.round(np.log(d[z]), 6) if sym in LOG_SYMBOLS else (d[z] / 100 if sym in DIV100_SYMBOLS else d[z])
        return d
    m = ts7.LOADERS['p'].load(sym)
    if src == 'resb':      # UTC -> broker time (Europe/Athens), as research/env_recognition/data.py
        m['t'] = m.t.dt.tz_localize('UTC').dt.tz_convert('Europe/Athens').dt.tz_localize(None)
        m = m.drop_duplicates('t').sort_values('t')
    return m[m.t >= LO].reset_index(drop=True)
def main(sym):
    for src in SRCS:
        m = load(sym, src); F = Frames(m, START); rows = []
        step = m.t.diff().dt.total_seconds().median() / 60
        print(sym, src, len(m), m.t.iloc[0], m.t.iloc[-1], 'step', step, flush=True)
        for k in [k for k in KEYS if k.endswith('@' + sym)]:
            try:
                tr = pd.DataFrame(BY_KEY[k].run(F, Env(F.m15_all))['trades'])
            except Exception as ex:
                print(k, src, 'ERR', ex, flush=True); continue
            if not len(tr): print(k, src, 0, flush=True); continue
            tc = [c for c in ('t', 'time', 'entry_t') if c in tr][0]
            tr = tr[pd.to_datetime(tr[tc]) >= START]
            R = tr.side * (tr.exit - tr.entry) / tr.risk - ts7.PIPS[sym] * 1e-4 / tr.risk
            rows.append(pd.DataFrame(dict(key=k, src=src, t=pd.to_datetime(tr[tc]).values, side=tr.side.values, R=R.values)))
            print(k, src, len(tr), f'{R.mean():+.3f}', flush=True)
        if rows: pd.concat(rows).to_pickle(OUT / f'{sym}_{src}.pkl')
SRCS = ('res', 'xm')
if __name__ == '__main__':
    SRCS = tuple(sys.argv[1].split(','))
    for s in sys.argv[2:]: main(s)
