"""EURUSD review data extended back to 2003 (2026-12-21; first 2016 on 12-20) so the user can draw areas in older years (2026-12-20).
Before 2018-12 the candles are Forex Tester M15 shifted to server time (US DST: UTC+3 / +2), then XM as before.  python3 mkreview_old.py"""
import sys, json, os; sys.path.insert(0, '/home/user/trade-app')
import pandas as pd
from mt5_ea.live.report import enc_bars
import mkreview as MR
SP = MR.SP; sym = 'EURUSD'
x = MR.load(sym); L = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); L = L[L.index < x.index[0]]
m = pd.concat([L[['o', 'h', 'l', 'c']], x]).sort_index()
o = {'sym': sym, 'dig': 5, 'start': '2021-12-01', 'old': '2003-06-01', 'from': {}, 'to': str(m.index[-1])[:16]}
for tf, rule, frm in (('M15', None, '2003-05-01'), ('H1', '1h', '2003-05-01'), ('H4', '4h', '2003-05-01'), ('D1', '1D', '2003-05-01')):
    y = m[m.index >= pd.Timestamp(frm)]
    y = y if rule is None else y.resample(rule, label='left', closed='left').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    o[tf] = enc_bars(y, 5); o['from'][tf] = str(y.index[0])[:10]
s = json.dumps(o, separators=(',', ':')); open(f'{SP}/review/data/{sym}.json', 'w').write(s); print(o['from'], o['to'], f'{len(s)/1e6:.2f} MB')
