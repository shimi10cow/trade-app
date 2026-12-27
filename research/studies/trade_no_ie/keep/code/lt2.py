import pandas as pd,numpy as np
A=pd.read_pickle('w25/final.pkl')
from uni import DY
cl={p:DY[p].c for p in DY}; pv=lambda p,ds:np.array([ (lambda s:s.values[max(np.searchsorted(s.index.values,d)-1,0)])(cl[p]) for d in ds])
for (n,p),g in A[A.lot.notna()].groupby(['strategy','pair']):
    if len(g)<10 or p=='NASDAQ100': continue
    b=g.day_start_balance.values/1e6; l=g.lot.values; P=pv(p,g.date); u=pv('USD/JPY',g.date); base=pv({'EUR':'EUR/USD','GBP':'GBP/USD','AUD':'AUD/USD'}.get(p[:3],'USD/JPY'),g.date); bj=u if p[:3]=='USD' else base*u
    tr=(cl[p]*0+1); vol=cl[p].pct_change().rolling(20).std(); v20=np.array([vol.values[np.searchsorted(vol.index.values,d)-1] for d in g.date]); yr=g.yr.values
    H={'定数':np.ones(len(g)),'1/価格':1/P,'価格':P,'1/ドル円':1/u,'1/元本円':1/bj,'元本円':bj,'1/vol20':1/v20}
    # smoothed balance? previous-trade balance alternatives
    o=[]
    for h,x in H.items():
        q=x/np.median(x); m=np.median(l/b/q)
        for w,f in(('四捨五入',np.round),('切捨て',lambda z:np.floor(z+1e-9))): o.append((max(int((np.abs(f(k*q*b*100)/100-l)<.004).sum()) for k in np.arange(m*.93,m*1.07,m*.0008)),h,w,round(float(np.std(l/b/q)/m*100),1)))
    o.sort(reverse=True); print(n,p,len(g),o[:3],'ばらつき%',{h:min(z[3] for z in o if z[1]==h) for h in H})
g=A[(A.strategy=='A')]; print([(str(d)[2:],round(b/1e4),l,round(l/b*1e6,3)) for d,b,l in zip(g.date,g.day_start_balance,g.lot)][::4])
