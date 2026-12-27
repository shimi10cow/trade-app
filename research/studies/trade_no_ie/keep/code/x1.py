from s1 import px,cap,C,L_
import pandas as pd,numpy as np,datetime as dt
A=pd.read_pickle('w25/final.pkl'); A=A[A.pips.notna()]
def ex(n,tz,a0,ents,exits,flt=lambda r:True,tol=3):
    g=[r for r in A[A.strategy==n].itertuples() if flt(r) and r.date<=L_]
    if not g: return
    off=np.array(sorted(set(ents)|set(exits))); ix={o:i for i,o in enumerate(off)}; V=np.full((len(g),len(off)),np.nan)
    for p in {r.pair for r in g}:
        k=[i for i,r in enumerate(g) if r.pair==p]; V[k]=px(p,[g[i].date for i in k],tz,off)
    s=np.array([1 if r.dir=='buy' else -1 for r in g]); y=np.array([r.pips for r in g]); o=[]
    for a in ents:
        for b in exits:
            if b<=a: continue
            e=s*(V[:,ix[b]]-V[:,ix[a]])-y; med=np.nanmedian(e); sp=med if -1<med<6 else 2.3
            o.append((int((np.abs(e-sp)<tol).sum()),round(float(np.nanmedian(np.abs(e-sp))),2),f'{a//60}:{a%60:02d}',f'{b//60}:{b%60:02d}',round(float(sp),1)))
    o.sort(key=lambda r:(-r[0],r[1])); print(n,tz,'件数',len(g),o[:6],flush=True)
R=lambda a,b,s=30:list(range(a,b+1,s))
fx=lambda r:r.pair!='NASDAQ100'
ex('H','JST',0,R(420,540),R(900,1860),fx); ex('H','NY',0,R(-360,-180,30),R(540,1260),fx)
ex('H','JST',0,R(420,540),R(900,1860),lambda r:r.pair=='NASDAQ100',12)
ex('K2','NY',0,R(0,180),R(120,1200)); ex('K2','JST',0,R(840,1020),R(960,1860))
ex('N2','LDN',0,R(720,930),R(900,1080,15)); ex('D','LDN',0,R(540,660),R(840,1080)); ex('L','LDN',0,R(420,660),R(660,1320)); ex('K1','NY',0,R(600,720),R(1080,1440)); ex('F','LDN',0,R(840,930,15),R(930,1020,15)); ex('J','NY',0,R(-60,60),R(120,300)); ex('M','JST',0,R(420,1500),R(480,1860),lambda r:True); ex('M','NY',0,R(-420,960),R(-360,1200)); ex('A4','JST',0,R(420,600,5),R(480,720,5))
