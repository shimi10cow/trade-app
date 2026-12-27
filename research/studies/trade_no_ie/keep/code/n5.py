from n1 import *
c=DY[UJ].c
def mj(a):
    n,legs,z1,z2,seed=a; off=np.arange(-1440,3000,15); V=grid(legs,z1,off); X=grid(legs,z2,off); q=np.concatenate([l[3] for l in legs]); q=np.random.default_rng(seed).permutation(q) if seed else q
    B=[]
    for i in range(len(off)-2):
        x=X[:,i+2:i+150]-V[:,[i]]-q[:,None]-2.2; h=(np.abs(x)<1.9).sum(0); j=int(h.argmax()); B.append((int(h[j]),fm(int(off[i])),fm(int(off[i+2+j]))))
    return n,z1,z2,seed,len(q),sorted(B,reverse=True)[:3]
# entry-only test: fixed entry, SL/TP style -> does actual pips lie within [mae,mfe] always, and exit hour concentrates?
def k2():
    y0=set(A[A.strategy=='K2'].date); days=[d for d in C if not GAP(d) and d<=L_]; y=np.array([d in y0 for d in days]); yr=np.array([d.year for d in days]); R=[]
    E4=['EUR/USD','EUR/GBP','EUR/JPY','EUR/AUD']; al=['USD/JPY','EUR/JPY','GBP/JPY']
    for k in(1,2,3,4,5,7,10):
        for nm,L in(('EUR4',E4),('EUR3(noJPY)',E4[:2]+E4[3:]),('EURUSD+EURGBP',E4[:2]),('EURJPY+EURGBP',[E4[2],E4[1]]),('EURUSD+EURJPY',[E4[0],E4[2]]),('EURJPY-GBPJPY',None)):
            z=lambda p:(DY[p].c.pct_change(k)/DY[p].c.pct_change().rolling(20).std())
            for md in('mean','min'):
                if L is None: s=z('EUR/JPY')-z('GBP/JPY')
                else: q=pd.concat([z(p) for p in L],axis=1); s=q.mean(axis=1) if md=='mean' else q.min(axis=1)
                f=s.shift(1).reindex(days).fillna(-99).values
                for th in np.unique(f[y]): m=f>=th; h=(m&y).sum(); R.append((round(2*h/(m.sum()+y.sum()),2),nm,md,k,round(float(th),2),int(h),int(m.sum())))
        # breakout of highs
        for p in E4:
            d=DY[p]; s=((d.c-d.l.rolling(k+1).min())/(d.h.rolling(k+1).max()-d.l.rolling(k+1).min())).shift(1).reindex(days).fillna(-9).values
            for th in np.unique(s[y]): m=s>=th; h=(m&y).sum(); R.append((round(2*h/(m.sum()+y.sum()),2),p+'pos','-',k,round(float(th),2),int(h),int(m.sum())))
    R.sort(reverse=True); return R[:6]
if __name__=='__main__':
    L1=[leg('A3',UJ,'buy')]; L4=[leg('A3',UJ,'buy'),leg('A4',UJ,'buy')]; M_=S_1['M両方']
    J=[(n,l,a,b,s) for n,l in(('A3',L1),('A3+A4',L4),('M',M_)) for a in TZ for b in TZ for s in(0,1,2,3)]
    with Pool(4) as P:
        rs=P.map(mj,J,chunksize=2)
    for r in rs: 
        if r[3]==0: print(*r[:3],r[4],r[5],'null',[x[5][0][0] for x in rs if x[:3]==r[:3] and x[3]])
    print('K2',*k2(),sep='\n ')
    print('--Dec 15+ '); r=lambda d,k:(c[c.index<d].iloc[-1]/c[c.index<d].iloc[-1-k]-1)*100
    for d in C:
        if d.month==12 and d.day>=15:
            y=A[(A.date==d)&A.pair.isin([UJ,'GBP/USD','EUR/USD'])&(A.r>.21)]; print(S_(d),round(r(d,1),2),round(r(d,5),2),' '.join(f"{q.pair}{q.dir[0]}{q.r:.2f}[{q.strategy}]" for q in y.itertuples()),'unseen',int(((A.date==d)&A.r.isna()).sum()))
    a=A[(A.strategy=='A3')&A.pips.notna()]; off=np.arange(0,1860,15); V=px(UJ,a.date,'JST',off); print('A3 path vs actual: every 90min from Fri 0:00 JST'); 
    for i,q in enumerate(a.itertuples()): print(S_(q.date),round(q.pips,1),[int(x) if x==x else None for x in (V[i,::6]-V[i,0])])
