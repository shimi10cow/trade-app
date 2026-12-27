import pandas as pd,numpy as np,datetime as dt,warnings; warnings.filterwarnings('ignore')
from multiprocessing import Pool
from uni import M1,DY
A=pd.read_pickle('w25/final.pkl'); L1=dt.date(2026,12,10); C=[x for x in DY['EUR/USD'].index if dt.date(2025,1,1)<=x<=L1]; Ci=pd.DatetimeIndex(C)
FXP=['USD/JPY','EUR/USD','GBP/USD','AUD/USD','USD/CHF','EUR/JPY','GBP/JPY','EUR/GBP','EUR/AUD']
CT={'NY17':('America/New_York',17),'NY16':('America/New_York',16),'NY15':('America/New_York',15),'NY24':('America/New_York',24),'UTC24':('UTC',24),'UTC22':('UTC',22),'LDN16':('Europe/London',16),'LDN17':('Europe/London',17),'LDN24':('Europe/London',24),'JST15':('Asia/Tokyo',15),'JST30':('Asia/Tokyo',30),'JST31':('Asia/Tokyo',31),'JST24':('Asia/Tokyo',24),'CET24':('Europe/Berlin',24)}
bd=pd.bdate_range('2024-10-10','2026-12-11')
def cser(p,tz,h):
    t=(bd+pd.Timedelta(hours=h)).tz_localize(tz,ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')-pd.Timedelta(minutes=1); d=M1[p]; i=np.searchsorted(d.index.as_unit('ns').asi8,t.as_unit('ns').asi8,side='right')-1; v=np.where(i>=0,d.close.values[np.maximum(i,0)],np.nan)
    s=pd.Series(v,bd); return s
SG={'USD':{'EUR/USD':-1,'GBP/USD':-1,'AUD/USD':-1,'USD/JPY':1,'USD/CHF':1},'JPY':{'USD/JPY':-1,'EUR/JPY':-1,'GBP/JPY':-1},'EUR':{'EUR/USD':1,'EUR/JPY':1,'EUR/GBP':1,'EUR/AUD':1},'GBP':{'GBP/USD':1,'GBP/JPY':1,'EUR/GBP':-1}}
ds=lambda s,p=None:set(A[(A.strategy==s)&(True if p is None else A.pair==p)&(A.date<=L1)].date)
mon={}; [mon.setdefault((x.year,x.month),[]).append(x) for x in C]; T3={v[-3] for k,v in mon.items() if k!=(2026,12)}; norm={x for x in C if x not in T3 and not(x.month==12 and x.day>=15)}
au=ds('F','AUD/USD'); F4=(ds('F','EUR/USD')-au)&norm
TG={'J':(ds('J'),set(C)),'K1':(ds('K1'),{x for x in C if x.weekday()<4}),'K1全':(ds('K1'),set(C)),'K2':(ds('K2'),set(C)),'F4':(F4,norm-au),'M':(ds('M'),set(C))}
ca=np.array(C); TB={k:(np.array([c in a for c in C]),np.array([c in b for c in C])) for k,(a,b) in TG.items()}
def job(k):
    tz,h=CT[k]; X={p:np.log(cser(p,tz,h)) for p in FXP}; r={p:x.diff() for p,x in X.items()}; out={t:[] for t in TB}
    fs={}
    late=0
    for p in FXP: fs[p]=[(p,1)]
    for c,m in SG.items(): fs['強'+c]=[(q,s) for q,s in m.items()]
    for nm,m in fs.items():
        for kd in(1,2,3,4,5,10):
            mv={q:X[q].diff(kd) for q,_ in m}
            V={'%':sum(s*mv[q] for q,s in m)/len(m)*100}
            for n in(14,20,60): V[f'z{n}']=sum(s*mv[q]/(r[q].rolling(n).std()*kd**.5) for q,s in m)/len(m); V[f'z{n}前']=sum(s*mv[q]/(r[q].rolling(n).std().shift(1)*kd**.5) for q,s in m)/len(m); 
            for vn,v in V.items():
                # last completed close strictly before calendar day d (NY24/UTC24/JST30+ of prev bday)
                x=v.shift(1).reindex(Ci).values
                for t,(y,b) in TB.items():
                    P=(y&b).sum()
                    for s in(1,-1):
                        z=np.where(np.isnan(x),-9e9,s*x)
                        for th in np.unique(np.quantile(z[y&b],np.linspace(0,.35,10))):
                            f=(z>=th)&b; tp=(f&y).sum(); out[t].append((round(2*tp/(f.sum()+P),3),int(tp),int(f.sum()),int(P),k,nm,f'{kd}日',vn,round(float(s*th),3)))
        for n in(5,10,20,30,50,60):
            if len(m)>1: continue
            v=X[nm]
            for u,w in(('安値',(v-v.rolling(n).min())*100),('高値',(v.rolling(n).max()-v)*100)):
                x=w.shift(1).reindex(Ci).values
                for t,(y,b) in TB.items():
                    f=(x<=0)&b; tp=(f&y).sum(); out[t].append((round(2*tp/(f.sum()+(y&b).sum()),3),int(tp),int(f.sum()),int((y&b).sum()),k,nm,f'{n}日{u}更新','',0))
    return {t:sorted(v,key=lambda r:-r[0])[:6] for t,v in out.items()}
if __name__=='__main__':
    with Pool(4) as P: R=P.map(job,CT,chunksize=1)
    for t in TB: v=sorted(sum((r[t] for r in R),[]),key=lambda r:-r[0]); print(t,*v[:8],sep='\n  ')
