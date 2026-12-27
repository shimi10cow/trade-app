import pandas as pd,numpy as np
R=pd.read_pickle('w25/ratio.pkl'); R['unit']=np.where(R.p.str.endswith('JPY'),1000,np.where(R.p=='NASDAQ100',R.uj,R.conv*10)); R['act']=R.pl/R.lot/R.unit; R=R[R.p!='NASDAQ100'].copy()
pr=R.px/np.where(R.p.str.endswith('JPY'),100,10000)
def ok(k,sp,g): return (np.abs(k*g.mv-sp-g.act)<np.maximum(1.0,.03*g.mv.abs()))
for p in ('USD/JPY','EUR/JPY','USD/CHF','GBP/JPY','EUR/GBP','EUR/USD','GBP/USD','AUD/USD'):
    g=R[R.p==p]; q=pr[g.index][R.p==p] if False else (g.px/(100 if p.endswith('JPY') else 10000)); best=[]
    for sp in np.arange(1,4.1,.2):
        best.append((int(ok(1,sp,g).sum()),'そのまま','',round(sp,1)))
        for ref in np.unique(np.quantile(q,np.linspace(0,1,40)).round(3 if p[-3:]!='JPY' else 1)):
            best.append((int(ok(q/ref,sp,g).sum()),'価格/基準',float(ref),round(sp,1))); 
        for J in range(140,164,1): best.append((int(ok(J/g.uj if p[-3:]=='USD' else g.uj/J,sp,g).sum()),'ドル円/基準',J,round(sp,1)))
    b={}; [b.__setitem__(x[1],max(b.get(x[1],(0,)),x)) for x in best]; print(p,len(g),list(b.values()))
