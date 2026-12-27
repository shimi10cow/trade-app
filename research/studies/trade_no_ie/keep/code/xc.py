import sys; from xq0 import L
from uni import M1
import pandas as pd,numpy as np
for n,o in(('USDJPY','USD/JPY'),('EURUSD','EUR/USD'),('USDCHF','USD/CHF'),('US100','NASDAQ100')):
    d=L(n,'M1'); d.index=(d.index-pd.Timedelta(hours=7)).tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT'); d=d[d.index.notna()]; d.index=d.index.tz_convert('UTC'); a=M1[o].close; pip=1 if n=='US100' else .01 if 'JPY' in n else .0001
    j=pd.concat([d.close,a],axis=1,join='inner'); j.columns=['x','o']; f=(j.x-j.o)/pip; print(n,'共通本数',len(j),'差の中央値',round(f.median(),2),'差の絶対値 中央/95%',round(f.abs().median(),2),round(f.abs().quantile(.95),2),'1分変化の相関',round(j.x.diff().corr(j.o.diff()),3),{k:round(j.x.diff().corr(j.o.shift(k).diff()),2) for k in(-60,60)})
u=L('USDJPY','M1')
for a,b in(('2026-02-26 23:00','2026-02-27 12:00'),('2025-07-03 23:00','2025-07-04 12:00')): print(a,'〜 XM本数',len(u[a:b]),'最大の空き(分)',u[a:b].index.to_series().diff().max())
