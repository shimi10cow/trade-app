from s1 import px,C,L_
import pandas as pd,numpy as np
A=pd.read_pickle('w25/final.pkl'); A=A[A.pl.notna()&(A.date<=L_)]
SP=dict(H=('JST',480,1740),K2=('NY',60,420),N2=('LDN',840,960),D=('LDN',600,960),F=('LDN',900,960),K1=('NY',660,1380),L=('LDN',540,1020),J=('NY',0,180),G1=('JST',480,660),G5=('JST',510,750),A=('JST',-55,590),B=('JST',595,900),C=('NY',60,420),E=('JST',1320,2040),A2=('LDN',540,1260),G4=('JST',1110,1260),G2=('JST',1080,1320),G6=('JST',480,780),G3=('JST',600,720),N=('LDN',900,960))
R=[]
for n,(tz,a,b) in SP.items():
    for p in A[A.strategy==n].pair.unique():
        g=A[(A.strategy==n)&(A.pair==p)]; g=g[[not(n=='A' and d.weekday()==0) for d in g.date]]
        if not len(g): continue
        V=px(p,list(g.date),tz,np.array([a,b])); s=np.where(g.dir=='buy',1,-1); R.append(pd.DataFrame(dict(n=n,p=p,d=list(g.date),lot=g.lot.values,pl=g.pl.values,mv=s*(V[:,1]-V[:,0]),px=V[:,0])))
R=pd.concat(R); 
from uni import DY
jp={p:DY[p].c for p in('USD/JPY','EUR/JPY','GBP/JPY')}; uj=np.array([jp['USD/JPY'].get(d,np.nan) for d in R.d]); R['uj']=uj
R['ype']=R.pl/R.lot  # yen per lot
R['q']=[1 if p.endswith('JPY') else np.nan for p in R.p]
ch=np.array([DY['USD/CHF'].c.get(d,np.nan) for d in R.d]); gb=np.array([DY['GBP/USD'].c.get(d,np.nan) for d in R.d]); au=np.array([DY['AUD/USD'].c.get(d,np.nan) for d in R.d])
R['conv']=np.where(R.p.str.endswith('JPY'),1,np.where(R.p.str.endswith('USD'),uj,np.where(R.p=='USD/CHF',uj/ch,np.where(R.p=='EUR/GBP',uj*gb,np.where(R.p=='EUR/AUD',uj*au,uj)))))
R['Q']=[f'{str(d.year)[2:]}Q{(d.month+2)//3}' for d in R.d]; R=R[R.mv.notna()]; R.to_pickle('w25/ratio.pkl')
def fit(g): # yen/unit slope with intercept = implied conversion
    if len(g)<4 or g.mv.std()==0: return np.nan
    k=g.conv.median(); x=g.mv.values*100000; y=g.ype.values
    # robust slope: median of pairwise
    i,j=np.triu_indices(len(x),1); dx=x[i]-x[j]; m=np.abs(dx)>np.median(np.abs(dx))*.5; return np.median((y[i]-y[j])[m]/dx[m])
for p,g in R.groupby('p'):
    if p=='NASDAQ100': continue
    print(p,{q:(round(float(fit(h)),1),'市場',round(float(h.conv.median()),1),len(h)) for q,h in g.groupby('Q')})
g=R[R.n=='K2'].sort_values('d'); g['ratio']=(g.pl/g.lot+230*10)/(g.mv*100000); print(g[['d','lot','pl','mv','px','ratio']].round(3).to_string())
h=R[(R.p=='NASDAQ100')].sort_values('d'); h['yen_per_pt_lot']=h.pl/h.lot/h.mv; print(h[['d','lot','pl','mv','px','uj','yen_per_pt_lot']].round(1).to_string())
