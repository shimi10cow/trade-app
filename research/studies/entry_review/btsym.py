import sys, time, pandas as pd, logging; sys.path.insert(0, '/home/user/trade-app')
from mt5_ea.live import report as RP
from mt5_ea.live.registry import BY_KEY
SYM = sys.argv[3] if len(sys.argv) > 3 else 'EURUSD'
keys = [k for k in BY_KEY if k.endswith('@'+SYM)]
t0 = time.time()
B, _ = RP.backtest(RP.CsvBars(sys.argv[1]), {SYM: keys}, pd.Timestamp('2021-12-01'), int(sys.argv[2]) if len(sys.argv) > 2 else 430, {})
df = pd.DataFrame(B); df.to_pickle(sys.argv[1] + '/trades.pkl'); print(len(df), 'trades', round(time.time() - t0), 's')
print(df.groupby('key').R.agg(['count', 'sum']).round(1))
