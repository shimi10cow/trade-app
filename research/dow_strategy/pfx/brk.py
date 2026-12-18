"""Broker-time loaders (2026-12-18). The pfx loaders (run_p / run_p2 / run_old / run_anc / ts7) read the raw files in UTC; the
EAs run on XM server time. Here: XM M15 (data/broker-bars, data/index-bars) where XM has dense M15 for the whole period,
else the research file converted UTC -> Europe/Athens (as research/env_recognition/data.py). Same interface as ts7.LOADERS."""
from pathlib import Path
import numpy as np, pandas as pd
import ts7
from mt5_ea.live.core import LOG_SYMBOLS, DIV100_SYMBOLS
XM = Path(__file__).parent.parent / 'xmbars'
NAME = dict(XAUUSD='GOLD', XAGUSD='SILVER')
XM_FROM = dict(EURUSD='1999', USDJPY='1999', GBPUSD='1999', EURJPY='1999', GBPJPY='1999', USDCHF='1999', USDCAD='1999', CHFJPY='1999',
               CADJPY='2007-03-01', US30='2016-10-27', US500='2016-10-27', US100='2016-10-27', JP225='2016-10-27')
_cache = {}
def xm(sym):
    if sym not in _cache:
        d = pd.read_csv(XM / f'{NAME.get(sym, sym)}_M15.csv.gz').rename(columns=dict(time='t', open='o', high='h', low='l', close='c'))
        d['t'] = pd.to_datetime(d.t); d = d[d.t >= XM_FROM[sym]][['t', 'o', 'h', 'l', 'c']].reset_index(drop=True)
        for z in 'ohlc':
            d[z] = np.round(np.log(d[z]), 6) if sym in LOG_SYMBOLS else (d[z] / 100 if sym in DIV100_SYMBOLS else d[z])
        _cache[sym] = d
    return _cache[sym]
def source(sym): return 'xm' if sym in XM_FROM else 'research->broker'
def _mk(start, lo, hi, base):
    class _L:
        START = start
        @staticmethod
        def load(sym):
            if sym in XM_FROM:
                d = xm(sym); return d[(d.t >= lo) & (d.t < hi)].reset_index(drop=True)
            m = base.load(sym)
            m['t'] = m.t.dt.tz_localize('UTC').dt.tz_convert('Europe/Athens').dt.tz_localize(None)
            return m.drop_duplicates('t').sort_values('t').reset_index(drop=True)
    return _L
LOADERS = {t: _mk(L.START, *ts7.LOADERS_RANGE[t], L) for t, L in ts7.LOADERS.items()} if hasattr(ts7, 'LOADERS_RANGE') else None
RANGE = {'p': ('2017-01-01', '2099-01-01'), 'old': ('2014-01-01', '2021-10-20'), 'anc': ('2004-01-01', '2016-10-20')}
LOADERS = {t: _mk(ts7.LOADERS[t].START, *RANGE[t], ts7.LOADERS[t]) for t in ('p', 'old', 'anc')}
def install():
    """Make every pfx script that reads ts7.LOADERS use broker time."""
    ts7.LOADERS.update(LOADERS); ts7._M = LOADERS['p']
