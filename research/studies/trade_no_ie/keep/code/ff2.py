import pandas as pd,numpy as np,datetime as dt
h=pd.read_pickle('ffh.pkl'); NY='America/New_York'; LD='Europe/London'; CE='Europe/Berlin'; TK='Asia/Tokyo'
def g(k,ns): return h[(h.Currency==k)&h.Event.isin(ns)]
for k in('USD','EUR','GBP','JPY'):
    x=h[h.Currency==k].Event.value_counts(); print(k,{a:int(b) for a,b in x.items() if any(z in a for z in('Rate','Statement','Conference','FOMC','Policy','Refin','Bid'))})
def show(n,x,tz): l=x.t.dt.tz_convert(tz); print(n,len(x),l.dt.strftime('%H').value_counts().to_dict(),l.dt.dayofweek.value_counts().to_dict(),{y:l[l.dt.year==y].dt.date.nunique() for y in range(2011,2026)})
show('FOMC',g('USD',['FOMC Statement','Federal Funds Rate']),NY); show('ECB',g('EUR',['Main Refinancing Rate','Minimum Bid Rate','ECB Press Conference']),CE); show('BOE',g('GBP',['Official Bank Rate','MPC Official Bank Rate Votes']),LD); show('BOJ',g('JPY',['BOJ Policy Rate','Monetary Policy Statement','BOJ Press Conference']),TK); show('NFP',g('USD',['Non-Farm Employment Change']),NY); show('CPI',g('USD',['CPI m/m','Core CPI m/m','CPI y/y']),NY)
