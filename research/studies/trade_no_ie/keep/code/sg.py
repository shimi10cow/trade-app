import pandas as pd,numpy as np,pickle,datetime as dt,sys
from multiprocessing import Pool
_,M1,DY,*_r=pickle.load(open('w25/uni.pkl','rb')); A=pd.read_pickle('w25/final.pkl'); L1=dt.date(2026,12,10)
S=A[(A.strategy=='S')&(A.date<=L1)]; act={(r.date,r.pair,r.dir) for r in S.itertuples()}; PR=sorted(S.pair.unique())
days=[d for d in DY['EUR/USD'].index if dt.date(2025,1,1)<=d<=L1 and d.weekday() in(1,2,3)]
# price grid each 30min, JST hour 6..30
H=np.arange(6,31,.5); V={}
for p in PR:
    c=M1[p].close; t=pd.DatetimeIndex([pd.Timestamp(d)+pd.Timedelta(hours=h) for d in days for h in H]).tz_localize('Asia/Tokyo').tz_convert('UTC')
    V[p]=c.values[np.searchsorted(c.index.as_unit('ns').asi8,(t.as_unit('ns')-pd.Timedelta(minutes=1)).asi8,side='right')-1].reshape(len(days),len(H))
N={}
for p in PR:
    D=DY[p]; r=D.c.pct_change(); lr=D.c; tr=pd.concat([D.h-D.l,(D.h-D.c.shift()).abs(),(D.l-D.c.shift()).abs()],axis=1).max(axis=1); g=lambda s:s.shift(1).reindex(days).ffill().values
    for n in(14,20,60): N[p,f'atr{n}']=g(tr.rolling(n).mean())
    for n in(20,60,100): N[p,f'sd{n}']=g(r.rolling(n).std()*D.c)
def job(a):
    nm,lb,t0,t1,step=a; out=[]; ev=[]
    js=[int(round((h-6)*2)) for h in np.arange(t0,t1+.01,step)]
    for p in PR:
        X=np.abs(np.stack([V[p][:,j]-V[p][:,j-int(lb*2)] for j in js],1))/N[p,nm][:,None]; sg=np.sign(np.stack([V[p][:,j]-V[p][:,j-int(lb*2)] for j in js],1)); ev.append((p,X,sg))
    allx=np.concatenate([np.nanmax(e[1],1) for e in ev]); best=(0,)
    for th in np.quantile(allx[~np.isnan(allx)],np.linspace(.93,.99,25)):
        for side in(1,-1):
            f=set()
            for p,X,sg in ev:
                hit=X>=th; i=np.where(hit.any(1))[0]; k=hit.argmax(1)
                f|={(days[q],p,'buy' if side*sg[q,k[q]]>0 else 'sell') for q in i}
            tp=len(f&act); F1=2*tp/(len(f)+len(act)); best=max(best,(round(F1,3),tp,len(f),round(th,3),'順張り' if side>0 else '逆張り',nm,lb,t0,t1,step))
    return best
if __name__=='__main__':
    print('実際',len(act),'日数',len(days)); J=[(nm,lb,t0,t1,st) for nm in('atr14','atr20','atr60','sd20','sd60','sd100') for lb in(2,2.5,3,4) for t0 in(13,15,16) for t1 in(20,22,23,24) for st in(1,.5)]
    with Pool(4) as P: R=P.map(job,J,chunksize=8)
    R.sort(reverse=True); print(*R[:15],sep='\n'); b={}
    for r in R: b.setdefault(r[5],r)
    print('物差し別'); print(*b.values(),sep='\n'); print('逆張りの最高',max([r for r in R if r[4]=='逆張り'],default=None))
