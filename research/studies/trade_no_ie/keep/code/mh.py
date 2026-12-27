from mo import SG,Z,ds,tg,dt,pd,np
from uni import M1
D=[(d,p) for d in ds for p in SG]; bars={}
from uni import DY
atr={}
for p in SG:
    D_=DY[p]; tr=pd.concat([D_.h-D_.l,(D_.h-D_.c.shift()).abs(),(D_.l-D_.c.shift()).abs()],axis=1).max(axis=1).rolling(14).mean().shift(1)*1e4
    for d in ds: atr[d,p]=tr.asof(d)
idx=pd.RangeIndex(0,48*60)
for z in('JST','LDN'):
  for d,p in D:
    t=pd.Timestamp(d).tz_localize(Z[z]).tz_convert('UTC'); m=M1[p].loc[t-pd.Timedelta(hours=1):t+pd.Timedelta(hours=54)]; r=m.reindex(pd.date_range(t,periods=54*60,freq='min')); c=r.close.ffill().bfill(); s=SG[p][0]
    cl=np.r_[c.values[0],c.values[:-1]]*1e4; hi=r.high.fillna(c).values*1e4; lo=r.low.fillna(c).values*1e4
    bars[z,d,p]=(s*cl,(s*hi if s<0 else s*hi),(s*lo),s)
# s=+1: sell EUR profit = entry-price ; s=-1: buy CHF profit = price-entry -> in signed space profit = S(entry)-S(price)
def run(z,e,x,sl,tp,rel):
    o=[]
    for d,p in D:
        c,h,l,s=bars[z,d,p]; E=c[e]; adv=np.maximum(h,l)[e:x]-E; fav=E-np.minimum(h,l)[e:x]; k=atr[d,p] if rel else 1; S=sl*k if sl else 9e9; T=tp*k if tp else 9e9
        i=np.argmax(adv>=S) if (adv>=S).any() else 10**9; j=np.argmax(fav>=T) if (fav>=T).any() else 10**9
        q=(-S if i<=j else T) if min(i,j)<10**9 else E-c[x]; o.append(q-SG[p][1]-tg[p][ds.index(d)])
    return np.abs(o)
import sys; R=[]
z=sys.argv[1]; ents=(1020,1050,1080) if z=='JST' else (540,555,570,600)
for e in ents:
  for x in list(range(e+60,e+960,30))+[1440+e,1440+420,1440+e-60]:
    for rel,sls,tps in((0,(0,20,25,30,40,50),(0,30,50,76,80,100)),(1,(0,.3,.5,.75,1),(0,.5,.75,1,1.5))):
      for sl in sls:
        for tp in tps:
          q=run(z,e,x,sl,tp,rel); R.append((int((q<3).sum()),round(float(np.minimum(q,20).sum())),z,e/60,x/60,rel,sl,tp))
R.sort(key=lambda r:(-r[0],r[1])); print(*R[:6],sep='\n'); R.sort(key=lambda r:r[1]); print('誤差順',*R[:3],sep='\n')
