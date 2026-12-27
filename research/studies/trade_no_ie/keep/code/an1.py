import pandas as pd,numpy as np
d=pd.read_csv('work/trades.csv'); print(d[d.pl.abs()<30][['date','pair','dir','lot','pl']])
d=d[d.pair.notna()].copy(); d['date']=pd.to_datetime(d.date.str[:10]); d['r']=d.lot/d.day_start_balance*1e6
d['wd']=d.date.dt.dayofweek; print(d[d.pair=='EUR/AUD'])
pd.set_option('display.width',250,'display.max_rows',900)
g=d.groupby('pair').agg(n=('pl','size'),buy=('dir',lambda x:(x=='buy').sum()),win=('pl',lambda x:(x>0).mean()),pl=('pl','sum'),avgw=('pl',lambda x:x[x>0].mean()),avgl=('pl',lambda x:x[x<=0].mean())); print(g.round(2))
for p in ['USD/JPY','EUR/USD','GBP/USD','AUD/USD','USD/CHF','NASDAQ100','EUR/JPY','GBP/JPY','EUR/GBP']:
    x=d[d.pair==p]; h,b=np.histogram(x.r,bins=np.arange(0.02,.75,.01)); print(p,' '.join(f'{b[i]:.2f}:{h[i]}' for i in range(len(h)) if h[i]))
d.to_pickle('work/d.pkl')
for m in range(1,13):
    x=d[d.date.dt.month==m]; print('M',m,len(x),round((x.pl>0).mean(),2),x.pl.sum())
