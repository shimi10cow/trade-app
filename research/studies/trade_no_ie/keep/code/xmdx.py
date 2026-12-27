import pandas as pd,pickle
from xq0 import L
N={'USD/JPY':'USDJPY','EUR/USD':'EURUSD','GBP/USD':'GBPUSD','AUD/USD':'AUDUSD','USD/CHF':'USDCHF','EUR/JPY':'EURJPY','GBP/JPY':'GBPJPY','EUR/GBP':'EURGBP','EUR/AUD':'EURAUD','NASDAQ100':'US100'}
o={}; z=pickle.load(open('w25/dx.pkl','rb'))
for p,n in N.items():
    d=L(n,'M15')['2023-05-31':]; d.index=d.index.tz_localize('Europe/Helsinki',ambiguous='NaT',nonexistent='NaT'); d=d[d.index.notna()]; k=(d.index.tz_convert('America/New_York')+pd.Timedelta(hours=7)).tz_localize(None).date
    g=d.groupby(k).agg(o=('open','first'),h=('high','max'),l=('low','min'),c=('close','last')); g=g[[x.weekday()<5 for x in g.index]]; o[p]=g[g.index>=z[p].index[0]]
    j=pd.concat([o[p].c,z[p].c],axis=1,join='inner'); print(p,len(o[p]),len(z[p]),'日足終値の差(bp) 中央/最大',round(((j.iloc[:,0]/j.iloc[:,1]-1).abs()*1e4).median(),2),round(((j.iloc[:,0]/j.iloc[:,1]-1).abs()*1e4).max(),1),'片方だけの日',len(set(o[p].index)^set(z[p].index[z[p].index<=pd.Timestamp('2026-12-11').date()])-{x for x in o[p].index if str(x)>'2026-12-11'}))
pickle.dump(o,open('xmw/w25/dx.pkl','wb'))
