import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from cl import *
import datetime as dt,pandas as pd,numpy as np
A=pd.read_pickle('w25/final.pkl'); Nd=set(A[A.strategy=='N'].date); L1=dt.date(2026,12,11); R=[]; keep={}
for h in(14,15,16,17,18):
  q=cser('NASDAQ100','America/New_York',h); q.index=[x.date() for x in q.index]; q=q[~q.index.duplicated()]
  bd=[x.date() for x in pd.bdate_range(q.index[0],q.index[-1])]
  for fill in(0,1):
    s=q.reindex(bd).ffill() if fill else q
    for n in range(3,9):
      for kind in('%','σ20','σ60','高値比','SMA比'):
        r=s.pct_change(n)
        v={'%':r*100,'σ20':r/s.pct_change().rolling(20).std(),'σ60':r/s.pct_change().rolling(60,min_periods=40).std(),'高値比':(s/s.rolling(n+1).max()-1)*100,'SMA比':(s/s.rolling(n*3).mean()-1)*100}[kind]
        days=[x for x in bd if dt.date(2025,1,2)<=x<=L1]; vv=v.reindex(bd).ffill().shift(1).reindex(days); ps=[x for x in days]; 
        for th in np.sort(vv[[x for x in days if x in Nd]].dropna().values):
            f=set(vv.index[vv<=th+1e-9]); tp=len(f&Nd); R.append((round(2*tp/(len(f)+len(Nd)),3),tp,len(f),len(Nd),h,fill,n,kind,round(float(th),2),sorted(map(str,f-Nd)),sorted(map(str,Nd-f))))
R.sort(key=lambda r:-r[0]); print(*R[:8],sep='\n')
q=cser('NASDAQ100','America/New_York',16); q.index=[x.date() for x in q.index]
print('L: 20日高値との差', [(str(x),round((q[q.index<x].iloc[-1]/q[q.index<x].iloc[-21:-1].max()-1)*100,2),'L' if x in set(A[A.strategy=='L'].date) else '-') for x in q.index if x.day>=25 and x>dt.date(2025,1,1) and q[q.index<x].iloc[-1]/q[q.index<x].iloc[-21:-1].max()>.995])
import jk2; print([x for x in dir(jk2) if not x.startswith('_')][:60])
