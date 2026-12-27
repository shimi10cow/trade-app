from uni import M1,DY
import pandas as pd,numpy as np,datetime as dt,collections
A=pd.read_pickle('w25/final.pkl'); g=A[(A.strategy=='M')]; ds=sorted(set(g.date))
I={p:M1[p].index.as_unit('ns').asi8 for p in('EUR/USD','USD/CHF')}; Cc={p:M1[p].close.values for p in I}
def P(p,t): i=np.searchsorted(I[p],t-60*10**9,side='right')-1; ok=(t-I[p][i])<4*3600*10**9; return np.where(ok,Cc[p][i],np.nan)
st=30; mins=np.arange(-24*60,72*60+1,st); hit={}; 
for d in ds:
    e=g[(g.date==d)&(g.pair=='EUR/USD')].pips.iloc[0]; c=g[(g.date==d)&(g.pair=='USD/CHF')].pips.iloc[0]
    if d>dt.date(2026,12,10): continue
    t0=pd.Timestamp(d).tz_localize('Asia/Tokyo').value; T=t0+mins*60*10**9; E=P('EUR/USD',T)*1e4; F=P('USD/CHF',T)*1e4; f=DY['USD/CHF'].c.asof(d)
    de=E[:,None]-E[None,:]; df=F[None,:]-F[:,None]   # [entry,exit]
    ok=np.zeros_like(de,bool)
    for k in(1,f/.8): ok|=(np.abs(de-1.6-e)<1.6)&(np.abs(df*k-2.1-c)<2.0)
    ok&=(mins[None,:]>mins[:,None]); hit[d]=ok; print(d,'月火水木金'[d.weekday()],round(e,1),round(c,1),'候補',ok.sum(),'夏' if pd.Timestamp(d).tz_localize('America/New_York').utcoffset().total_seconds()==-14400 else '冬')
print('日',len(hit))
off={}
for tz in('Asia/Tokyo','America/New_York','Europe/London'):
    for d in hit: off[tz,d]=int((pd.Timestamp(d).tz_localize(tz).value-pd.Timestamp(d).tz_localize('Asia/Tokyo').value)/6e10)
n=len(mins); r=[]
clk=list(range(-600,2880,st))
for tz in('Asia/Tokyo','America/New_York','Europe/London'):
    for tx in('Asia/Tokyo','America/New_York','Europe/London'):
        cn=collections.Counter()
        for d,ok in hit.items():
            for i,j in zip(*np.where(ok)): cn[int(mins[i])-off[tz,d],int(mins[j])-off[tx,d]]+=1
        r+=[(v,tz[-5:],f'{k[0]/60}',tx[-5:],f'{k[1]/60}') for k,v in cn.most_common(6)]
r.sort(key=lambda x:-x[0]); print('固定時刻',*r[:10],sep='\n ')
cn=collections.defaultdict(set); ce=collections.defaultdict(set); ci=collections.defaultdict(set)
for d,ok in hit.items():
    for i,j in zip(*np.where(ok)):
        cn[int(mins[j]-mins[i])].add(d)
        for tz in('Asia/Tokyo','America/New_York','Europe/London'): ce[tz[-5:],int(mins[j])-off[tz,d]].add(d); ci[tz[-5:],int(mins[i])-off[tz,d]].add(d)
s=lambda q:[(k if isinstance(k,tuple) else k/60,len(v)) for k,v in sorted(q.items(),key=lambda t:-len(t[1]))[:8]]
print('保有時間固定',s(cn)); print('出口固定',[((a,m/60),c) for (a,m),c in s(ce)]); print('入口固定',[((a,m/60),c) for (a,m),c in s(ci)])
