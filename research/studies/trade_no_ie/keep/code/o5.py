from cl import *
D10=set(A[(A.strategy=='F')&(A.pair=='EUR/USD')].date)-set(A[(A.strategy=='F')&(A.pair!='EUR/USD')].date); D9={d for d in D10 if d<=L1}; print(sorted(map(str,D10)))
b=pd.bdate_range('2024-11-10','2026-12-10'); P=['EUR/USD','USD/JPY','USD/CHF','GBP/USD','EUR/JPY','EUR/GBP','NASDAQ100']
def at(p,m):
    t=(b+pd.Timedelta(minutes=m)).tz_localize('Asia/Tokyo').tz_convert('UTC')-pd.Timedelta(minutes=1); d=M1[p]; i=np.searchsorted(d.index.as_unit('ns').asi8,t.as_unit('ns').asi8,side='right')-1; v=np.where(i>=0,d.close.values[np.maximum(i,0)],np.nan); return pd.Series(v,b)
c=pd.DatetimeIndex(Ci); y=np.array([x in D9 for x in C]); wd=np.array([x.weekday() for x in C]); dy=np.array([x.day for x in C]); o=[]
B={'全日':np.ones(len(C),bool),'木':wd==3,'木金':wd>=3}
def add(nm,s):
    x=s.reindex(c).values
    for bn,ba in B.items():
        yy=y&ba; Pn=y.sum()
        for g in(1,-1):
            z=np.where(np.isnan(x),-9e9,g*x)
            for th in np.unique(np.quantile(z[yy],[0,.1,.2,.3])):
                f=(z>=th)&ba; o.append((round(2*(f&yy).sum()/(f.sum()+Pn),3),int((f&yy).sum()),int(f.sum()),bn,nm,round(float(g*th),3)))
for p in P:
    H={h:np.log(at(p,h*60)) for h in range(-48,18)}; dd=np.log(DY[p].c); dd.index=pd.DatetimeIndex(dd.index); 
    sd=dd.diff().rolling(20).std().shift(1).reindex(b)
    for e in(17,16,15,9,8,7,6,5,0):
        for k in(1,2,3,4,6,8,9,10,12,15,16,17,24,36,48):
            if e-k<-48: continue
            m=(H[e]-H[e-k]); add(f'{p} {e-k}時→{e}時%',m*100); add(f'{p} {e-k}時→{e}時/σ20',m/sd)
        for kd in(1,2,3,5,10): m=H[e]-H[e].shift(kd); add(f'{p} {e}時 {kd}日%',m*100); add(f'{p} {e}時 {kd}日/σ',m/sd)
        for n in(5,10,20,30,50): add(f'{p} {e}時 {n}日安値比',(H[e]-H[e].rolling(n).min())*100); add(f'{p} {e}時 {n}日高値比',(H[e]-H[e].rolling(n).max())*100)
o.sort(key=lambda t:-t[0]); print(*o[:14],sep='\n')
print([ (str(d),'月火水木金'[d.weekday()],d.day) for d in sorted(D10)])
