from bt5 import *
def z(p,k=1,N=60): r=D[p].pct_change(k); return (r/r.rolling(N).std()).shift(1)
NC=D['NAS100USD']; zn=z('NAS100USD'); 
gt=set()
for v in mon.values():
    for q in(10,15,20,25):
        w=[d for d in v if d.day<=q and d not in JP]; 
        if w: gt.add(w[-1])
f=lambda s,op,t:{d for d in C if (s.get(d,0)>=t if op>0 else s.get(d,0)<=-t)}
J_=[('G5買 1.5σ','USDJPY',1,f(zn,-1,1.5)-gt-T(-1)-US-JP,JS,510,750,2.1),('G5売 1.5σ','USDJPY',-1,f(zn,1,1.5)-US-JP,JS,510,750,2.1)]
for p,c_ in(('NAS100USD',3),('USDJPY',2.1),('USDCHF',2.1)): J_+=[(f'H買 2σ {p}',p,1,f(zn,-1,2),JS,480,1740,c_),(f'H売 2σ {p}',p,-1,f(zn,1,2),JS,480,1740,c_)]
g=lambda d_:-(sum((np.log(D[a])*s).diff(1)/(np.log(D[a])*s).diff(1).rolling(60).std() for a,s in d_)/len(d_)).shift(1)
gbp=g([('GBPUSD',1),('GBPJPY',1),('EURGBP',-1)]); J_.append(('J ポンド弱','GBPUSD',-1,f(gbp,1,.85),NYT,0,180,2.1))
bc=[(1,'EURJPY'),(1,'GBPJPY'),(1,'USDJPY')]; AJ=np.log(D['AUDUSD'])+np.log(D['USDJPY'])
j=-(np.log(D['EURJPY'])+np.log(D['GBPJPY'])+np.log(D['USDJPY'])+AJ)/4; j=j.diff(3); jz=(j/j.rolling(60).std()).shift(1); J_.append(('K1 円強','EURJPY',1,{d for d in f(jz,1,1.26) if d.weekday()<4},NYT,660,1380,3.2))
e=[np.log(D[p]).diff(3) for p in('EURUSD','EURGBP','EURJPY','EURAUD')]; ez_=(sum(x/x.rolling(60).std() for x in e)/4).shift(1); J_.append(('K2 ユーロ強','EURJPY',-1,f(ez_,1,1.0),NYT,60,420,3.2))
for a in J_: run(*a)
