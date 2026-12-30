"""Builds EURUSD_long_server.pkl (M5 bars in MT5 server time) from the repo's EURUSD_m1_M5.csv.gz, which is UTC.
Server time = UTC+2, or UTC+3 while New York is on summer time (12/24 fix: before it, every time was 2-3 hours off)."""
import pandas as pd, sys, os
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'EURUSD_m1_M5.csv.gz'); OUT=sys.argv[1] if len(sys.argv)>1 else 'EURUSD_long_server.pkl'
d=pd.read_csv(SRC,usecols=['time','open','high','low','close'],parse_dates=['time']).rename(columns={'open':'o','high':'h','low':'l','close':'c'})
utc=d.time.dt.tz_localize('UTC'); ny_dst=utc.dt.tz_convert('America/New_York').map(lambda t:bool(t.dst()))
d.index=(d.time+pd.to_timedelta(2+ny_dst.astype(int),unit='h')).values; d.index.name=None
d[['o','h','l','c']].to_pickle(OUT); print(len(d),d.index[0],d.index[-1])
