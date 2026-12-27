from s1 import px
import pandas as pd,numpy as np,datetime as dt
A=pd.read_pickle('w25/final.pkl'); F=A[A.strategy=='F']; au=set(F[F.pair=='AUD/USD'].date)
gb=set(F[F.pair=='GBP/USD'].date); g=F[(F.pair=='EUR/USD')&~F.date.isin(au)&~F.date.isin(gb)&F.pips.notna()]; print(g[['date','lot','r','pips','時刻照合','照合差']].assign(wd=[d.weekday() for d in g.date]).to_string())
y=g.pips.values
for tz in('JST','LDN','NY'):
    off=np.arange(-300,2900,30); V=px('EUR/USD',list(g.date),tz,off); o=[]
    for i in range(len(off)):
        for j in range(i+1,len(off)):
            e=-(V[:,j]-V[:,i])-y; o.append((int((abs(e-1.6)<2.5).sum()),round(float(np.nanmedian(abs(e-1.6))),1),off[i]/60,off[j]/60))
    o.sort(key=lambda t:(-t[0],t[1])); print(tz,len(g),o[:6])
