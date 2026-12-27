import pandas as pd,numpy as np,pickle
A=pd.read_pickle('w25/final.pkl'); o={}
for (n,p),g in A[A.lot.notna()].groupby(['strategy','pair']):
    b=g.day_start_balance.values/1e6; l=g.lot.values; u=.1 if p=='NASDAQ100' else .01; m=np.median(l/b); best=(0,)
    for k in np.unique(np.round(np.arange(m*.88,m*1.14,.0005),4)):
        for w,f in(('四捨五入',np.round),('切捨て',lambda x:np.floor(x+1e-9))):
            best=max(best,(int((np.abs(f(k*b/u)*u-l)<u*.4).sum()),w,float(k)))
    rng=[float(k) for k in np.unique(np.round(np.arange(m*.88,m*1.14,.0005),4)) if (np.abs((np.round if best[1]=='四捨五入' else (lambda x:np.floor(x+1e-9)))(k*b/u)*u-l)<u*.4).sum()==best[0]]
    k=float(np.mean(rng)); o[n,p]=(k,best[1],u); print(n,p,f'{best[0]}/{len(g)}',best[1],round(k,4),(rng[0],rng[-1]))
pickle.dump(o,open('w25/lots.pkl','wb'))
