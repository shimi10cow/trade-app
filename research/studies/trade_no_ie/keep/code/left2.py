import pandas as pd,datetime as dt,numpy as np
from uni import DY,M1
A=pd.read_pickle('w25/final.pkl'); D=dt.date
print(A[A.date==D(2026,12,24)][['date','seq','pair','dir','lot','pl','pips','strategy']].to_string())
for d in(D(2026,2,27),D(2025,7,4),D(2026,7,3),D(2026,7,17),D(2026,10,19),D(2026,3,25),D(2026,1,28),D(2025,10,30),D(2026,3,2),D(2025,4,1),D(2026,1,16),D(2026,2,6)):
    g=A[A.date==d].sort_values('seq'); print(d,'月火水木金'[d.weekday()],[(x.strategy,x.pair[:7],x.dir,round(x.pips,1)) for x in g.itertuples()])
print('月末・20・25のB: 前倒しになった日')
B=set(A[A.strategy=='B'].date); As=set(A[A.strategy=='A'].date)
import trig; print([x for x in dir(trig) if x.isupper()])
JH=set(getattr(trig,'JPH',getattr(trig,'JH',[])))
for y in(2025,2026):
  for m in range(1,13):
    for k in(20,25,0):
      e=(pd.Timestamp(y,m,1)+pd.offsets.MonthEnd(0)).date() if k==0 else D(y,m,k); s=e
      while s.weekday()>4 or s in JH: s-=dt.timedelta(1)
      if s!=e: print(e,'→',s,'月火水木金'[s.weekday()],'祝' if e in JH else '','B' if s in B else '-','A' if s in As else '-',end=' | ')
print()
N=DY['NASDAQ100'].c; import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from cl import cser
q=cser('NASDAQ100','America/New_York',16); q.index=[x.date() for x in q.index]; Nd=sorted(set(A[A.strategy=='N'].date))
r=pd.Series({x:q[q.index<x].iloc[-1]/q[q.index<x].iloc[-6]-1 for x in q.index[8:]})*100
print('N境目',[(str(x),round(v,2),'N' if x in Nd else '-') for x,v in r.items() if x>=D(2025,1,1) and (v<-4.3 or x in Nd)])
# data gaps on author-suspect days
for d in(D(2026,2,27),D(2026,10,19),D(2026,7,17)):
    m=M1['USD/JPY']; t=pd.Timestamp(d).tz_localize('Asia/Tokyo'); print(d,'USDJPY 8-15時の本数',len(m.loc[t+pd.Timedelta(hours=8):t+pd.Timedelta(hours=15)]))
