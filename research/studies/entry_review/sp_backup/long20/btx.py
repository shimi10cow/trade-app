"""Backtest the EAs of one symbol (FROM) on another symbol's bars (TO): what would the EURUSD rules do on GBPUSD?  python3 btx.py DIR DAYS TO FROM"""
import sys, time, pandas as pd; sys.path.insert(0, '/home/user/trade-app')
from mt5_ea.live import report as RP
from mt5_ea.live.registry import BY_KEY
d, days, to, frm = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
keys = [k for k in BY_KEY if k.endswith('@' + frm)]
t0 = time.time(); B, _ = RP.backtest(RP.CsvBars(d), {to: keys}, pd.Timestamp('2021-12-01'), days, {})
df = pd.DataFrame(B); df['key'] = df.key.str.replace('@' + frm, '*', regex=False); df.to_pickle(f'{d}/trades_x{frm}.pkl')
print(len(df), 'trades', round(time.time() - t0), 's'); print(df.groupby('key').R.agg(['count', 'sum', 'mean']).round(2))
