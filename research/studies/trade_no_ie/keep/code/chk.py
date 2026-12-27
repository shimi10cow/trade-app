from trig import *; import pickle
A=pickle.load(open('w25/lab.pkl','rb')); L_=dt.date(2026,12,10); mon0=lambda d:d.weekday()==0
R={'A':('JST',-55,590),'B':('JST',595,900),'C':('NY',60,420),'D':('LDN',600,960),'N2':('LDN',840,960),'E':('JST',1320,2040),'F':('LDN',900,960),'N':('LDN',900,960),'G1':('JST',480,660),'G2':('JST',1080,1320),'G3':('JST',600,720),'G4':('JST',1110,1260),'G5':('JST',510,750),'G6':('JST',480,780),'H':('JST',480,1740),'J':('NY',0,180),'K1':('NY',660,1380),'K2':('NY',60,420),'L':('JST',1020,1500),'S':('NY',600,900),'A2':('LDN',540,1260)}
rng=np.random.default_rng(1); A['model_pips']=np.nan; A['mae']=np.nan; rows=[]
def mdl(y,tz,a,b):
    o=np.full(len(y),np.nan); mae=o.copy(); g=np.arange(a,b+1,5)
    for p in y.pair.unique():
        k=(y.pair==p).values; v=px(p,y.date[k],tz,g); s=np.where(y.dir[k]=='buy',1,-1); x=s[:,None]*(v-v[:,[0]]); o[k]=x[:,-1]; mae[k]=np.nanmin(x,axis=1)
    return o,mae
for n,(tz,a,b) in R.items():
    y=A[(A.strategy==n)&A.pips.notna()&(A.date<=L_)&(A.pair!='NASDAQ100')]
    o,mae=mdl(y,tz,a,b)
    if n=='A': k=np.array([d.weekday()==0 for d in y.date]); o2,m2=mdl(y[k],'JST',430,590); o[k]=o2; mae[k]=m2
    A.loc[y.index,'model_pips']=o; A.loc[y.index,'mae']=mae; tol=2.0; c=np.where(y.pair.str.contains('GBP/JPY|EUR/JPY'),3.2,2.1); hit=np.abs(o-y.pips.values-c)<tol
    # placebo: same duration at random offsets
    ph=[]
    for q in rng.integers(-24,25,24)*30:
        if abs(q)<90: continue
        z,_=mdl(y,tz,a+int(q),b+int(q)); ph.append(np.nanmean(np.abs(z-y.pips.values-c)<tol))
    un=y[~hit]; um=mae[~hit]; un_p=un.pips.values
    yr=np.array([d.year for d in y.date]); rows.append((n,len(y),hit.sum()))
    print(f"{n:3s} {tz} {fm(a)}->{fm(b)} n{len(y)} hit {hit.mean()*100:.0f}% (25:{hit[yr==2025].mean()*100:.0f} 26:{hit[yr==2026].mean()*100:.0f}) placebo max{max(ph)*100:.0f} mean{np.mean(ph)*100:.0f} | corr {np.corrcoef(np.nan_to_num(o),y.pips)[0,1]:.2f} | miss(actual/model/mae):",[f'{p:.0f}/{m:.0f}/{q:.0f}' for p,m,q in list(zip(un_p,o[~hit],um))[:14]])
pickle.dump(A,open('w25/lab2.pkl','wb'))
print('\nshock deterministic'); I=A[(A.strategy=='S')&A.pips.notna()&(A.date<=L_)]; off=np.arange(-300,2400,30); V=np.stack([px(r.pair,[r.date],'JST',off)[0] for r in I.itertuples()]); sg=np.where(I.dir=='buy',1,-1)
atr=np.array([((DY[p].h-DY[p].l).rolling(20).mean().shift(1).get(d,np.nan))*mult(p) for p,d in zip(I.pair,I.date)]); ny=px  # exit cap
cap=np.array([int((pd.Timestamp(d)+pd.Timedelta(hours=15)).tz_localize(TZ['NY']).tz_convert(TZ['JST']).tz_localize(None).timestamp()-pd.Timestamp(d).timestamp())//60 for d in I.date]); pv=I.pips.values; perm=[rng.permutation(len(pv)) for _ in range(20)]; out=[]
for st in(60,30):
  for k in(1,2,3,4,6):
    for th in np.arange(.5,1.6,.1):
        for hold in(3,4,5,6,8,'cap','min6cap'):
            m=np.full(len(I),np.nan)
            for i in range(len(I)):
                for t in range(840,1441,st):
                    a=(t+300)//30; w=sg[i]*(V[i,a]-V[i,a-k*2])
                    if w>=th*atr[i]:
                        x=t+hold*60 if isinstance(hold,int) else cap[i] if hold=='cap' else min(cap[i],t+360)
                        if x>t: m[i]=sg[i]*(V[i,(x+300)//30]-V[i,a])
                        break
            h=np.abs(m-pv-2.3)<2; out.append((int(h.sum()),round(np.mean([(np.abs(m-pv[q]-2.3)<2).sum() for q in perm]),1),int(np.isfinite(m).sum()),st,k,round(th,1),hold))
out.sort(key=lambda q:-q[0]); [print(q) for q in out[:8]]; print('n',len(I))
gx=gb((10,15,20,25)); w=[d for d in lw_ if d<=L_] if (lw_:={max(d for d in bd[k] if d.weekday()==2) for k in YM}) else 0; b=D(UJ,'buy',.29,.36); print('last Wed nonGotobi',len([d for d in w if d not in gx and not GAP(d)]),'traded',len([d for d in w if d in b and d not in gx]),'not:',[S_(d) for d in sorted(w) if d not in b and not GAP(d)])
