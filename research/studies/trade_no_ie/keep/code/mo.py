from uni import M1
import pandas as pd,numpy as np,datetime as dt
A=pd.read_pickle('w25/final.pkl'); g=A[A.strategy=='M']; ds=[d for d in sorted(set(g.date)) if d<dt.date(2026,12,10)]
Z={'JST':'Asia/Tokyo','LDN':'Europe/London','NY':'America/New_York'}
SG={'EUR/USD':(1,1.6),'USD/CHF':(-1,2.1)}; I={p:M1[p].index.as_unit('ns').asi8 for p in SG}; Cc={p:M1[p].close.values*1e4 for p in SG}
P=lambda p,t:Cc[p][np.searchsorted(I[p],t-60*10**9,side='right')-1]
st=15; tg={p:np.array([g[(g.date==d)&(g.pair==p)].pips.iloc[0] for d in ds]) for p in SG}
def tab(p,z,m): return np.array([P(p,pd.Timestamp(d).tz_localize(Z[z]).value+m*60*10**9) for d in ds])
mi=np.arange(-720,4*1440,st); T={(p,z):tab(p,z,mi) for p in SG for z in Z}
R=[]
for zi in Z:
  for i in np.where(mi<1440+360)[0]:
    for zo in Z:
      e=0; n=0
      for p in SG:
        q=SG[p][0]*(T[p,zi][:,i][:,None]-T[p,zo])-SG[p][1]-tg[p][:,None]; q=np.abs(q); e=e+np.minimum(q,20).sum(0); n=n+(q<3).sum(0)
      ok=mi>mi[i]
      for j in np.where(ok&(n>=np.partition(np.where(ok,n,-1),-2)[-2]))[0]: R.append((int(n[j]),round(float(e[j]),0),zi,mi[i]/60,zo,mi[j]/60))
R.sort(key=lambda r:(-r[0],r[1])); print('対象',len(ds)*2); print(*R[:12],sep='\n')
R.sort(key=lambda r:r[1]); print('誤差順'); print(*R[:12],sep='\n')
