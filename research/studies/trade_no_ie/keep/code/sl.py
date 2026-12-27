from s1 import px,C,L_,tr,mult,TZ
import pandas as pd,numpy as np
A=pd.read_pickle('w25/final.pkl'); A=A[A.pips.notna()&(A.date<=L_)]
SP=dict(H=('JST',480,1740),K2=('NY',60,420),N2=('LDN',840,960),D=('LDN',600,960),F=('LDN',900,960),K1=('NY',660,1380),L=('LDN',540,1020),J=('NY',0,180),G1=('JST',480,660),G5=('JST',510,750),A=('JST',-55,590),B=('JST',595,900),C=('NY',60,420),E=('JST',1320,2040),A2=('LDN',540,1260))
for n,(tz,a,b) in SP.items():
    g=[r for r in A[A.strategy==n].itertuples() if not(n=='A' and r.date.weekday()==0)]; off=np.arange(a,b+1); W=[]
    for p in {r.pair for r in g}:
        h=[r for r in g if r.pair==p]; V=px(p,[r.date for r in h],tz,off); at=tr(p).rolling(14).mean().shift(1)*mult(p)
        for r,v in zip(h,V): W.append((r,(1 if r.dir=='buy' else -1)*(v-v[0]),at.get(r.date,np.nan)))
    def ev(sl,tp,u):
        k=0
        for r,q,A_ in W:
            m=A_ if u=='ATR' else 1; i=np.where(q<=-sl*m)[0]; j=np.where(q>=tp*m)[0]; i=i[0] if len(i) else 9**9; j=j[0] if len(j) else 9**9
            z=q[-1] if i==j else (-sl*m if i<j else tp*m); k+=abs(z-2.3-r.pips)<max(3,.03*abs(r.pips))
        return k
    b0=ev(1e9,1e9,'pip'); 
    if n=='H': GR=[('ATR',np.arange(.3,2.6,.1))]
    else: GR=[('pip',[10,15,20,25,30,35,40,45,50,60,70,80,100]),('ATR',np.arange(.2,1.6,.1))]
    res=[]
    for u,G in GR:
        for x in G: res.append((ev(x,1e9,u),f'損切{x:.3g}{u}')); res.append((ev(1e9,x,u),f'利確{x:.3g}{u}'))
    res.sort(key=lambda r:-r[0]); bad=[(str(r.date)[2:],r.pair[:3]+r.pair[4:7],r.dir[0],round(r.pips),round(q[-1]-2.3),'最大逆行',round(np.nanmin(q)),'順行',round(np.nanmax(q)),'ATR',round(A_)) for r,q,A_ in W if not abs(q[-1]-2.3-r.pips)<max(3,.03*abs(r.pips))]
    print(n,'件数',len(W),'時間だけ',b0,'改善上位',res[:4]); 
    if n in('H','K2','N2','L','K1','D','G5','G1'): print('   ズレ',*bad[:13],sep='\n    ')
