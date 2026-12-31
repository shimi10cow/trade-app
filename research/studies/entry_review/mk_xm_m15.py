"""12/31: <SYM>_long_server.pkl from an XM M15 file (origin/data/index-bars:research/data/index_bars/<SYM>_M15.csv.gz), which is already in
server time (no shift). Bars are kept from FROM (default 2016-05-01: before that the file has daily bars only; 2016-05..10 are hourly, 15-minute from 2016-11).
args: src.csv.gz out.pkl"""
import pandas as pd, sys, os
b = pd.read_csv(sys.argv[1], parse_dates=['time']).set_index('time').loc[os.environ.get('FROM', '2016-05-01'):]
b = b.rename(columns={'open': 'o', 'high': 'h', 'low': 'l', 'close': 'c'})[['o', 'h', 'l', 'c']]; b.index.name = None
b.to_pickle(sys.argv[2]); print(len(b), b.index[0], b.index[-1])
