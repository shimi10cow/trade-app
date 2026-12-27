from trig import *; import pickle
A=pickle.load(open('w25/lab.pkl','rb'))
# NAS: scale unknown multiplier m: pips = m*sg*(x-e)-c ; grid of times, robust fit
y=A[(A.pair=='NASDAQ100')&A.pips.notna()&(A.date<=dt.date(2026,12,10))]
sg=np.where(y.dir=='buy',1,-1); print('raw',[(S_(d),s,round(float(v),1)) for d,s,v in zip(y.date,y.dir,y.pips)][:40])
off=np.arange(0,2160,15); out=[]
for tz in('JST','NY'):
    o=off if tz=='JST' else np.arange(-600,1500,15); V=px('NASDAQ100',y.date,tz,o); q=y.pips.values
    for i in range(len(o)):
        X=sg[:,None]*(V-V[:,i:i+1])
        for j in range(i+4,len(o)):
            x=X[:,j]; k=np.isfinite(x); 
            if k.sum()<len(q)*.85: continue
            m=np.median(q[k]/np.where(np.abs(x[k])<5,np.nan,x[k])[...]) if 0 else np.nanmedian(np.where(np.abs(x[k])>30,q[k]/x[k],np.nan))
            r=q[k]-m*x[k]; out.append((round(float(np.median(np.abs(r))/max(abs(m),1e-9)),1),tz,fm(int(o[i])),fm(int(o[j])),round(float(m),3),round(float(np.corrcoef(x[k],q[k])[0,1]),3)))
out.sort(); [print(*q) for q in out[:12]]; out.sort(key=lambda q:-q[-1]); print('corr'); [print(*q) for q in out[:8]]
# A2 / A3 pips table for eyeballing, with holds spanning days
for n in('A2','A3','A4'):
    y=A[(A.strategy==n)&A.pips.notna()&(A.date<=dt.date(2026,12,10))]; print(n,[(S_(r.date),round(r.pips,1)) for r in y.itertuples()])
    q=y.pips.values; R=[]
    for tz in('JST','LDN','NY'):
        o=np.arange(-1440,2880,10); V=px(UJ,y.date,tz,o)
        for i in range(len(o)):
            E=(V[:,i:]-V[:,i:i+1])-q[:,None]; h=(np.abs(E-2.1)<1.3).sum(0)
            for j in np.argsort(h)[-1:]: R.append((int(h[j]),tz,fm(int(o[i])),fm(int(o[i+j]))))
    R.sort(reverse=True); print('  best',R[:6])
