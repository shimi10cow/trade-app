import sys; from trig import *
def feats(tz,ent,days):
    F={}; i0=[ix[d] for d in days]
    for p in M1:
        n=p.replace('/','')[:6]; v=px(p,days,tz,np.array([ent]))[:,0]; c=DY[p].c; r=c.pct_change()*100; g=lambda s:s.shift(1).reindex(days).values
        F[n+' 当日']=(v/ (c.shift(1).reindex(days).values*mult(p))-1)*100
        for k in(1,2,3,5,10,20): F[n+f' {k}日']=g((c/c.shift(k)-1)*100)
        F[n+' 1日z20']=g(r/r.rolling(20).std().shift(1)); 
        for w in(10,20,50): F[n+f' z{w}']=g((c-c.rolling(w).mean())/c.rolling(w).std())
        rg=(DY[p].h-DY[p].l); F[n+' 値幅比']=g(rg/rg.rolling(20).mean().shift(1)); F[n+' 終値位置']=g((c-DY[p].l)/rg)
    F['曜日']=np.array([d.weekday() for d in days],float); F['日']=np.array([d.day for d in days],float); F['月末まで']=np.array([len(bd[(d.year,d.month)])-bd[(d.year,d.month)].index(d) for d in days],float)
    return F
def go(a):
    n,X,tz,ent,exc=a; days=[d for d in C if not GAP(d) and d<=dt.date(2026,12,10) and d not in exc]; y=np.array([d in X for d in days]); F=feats(tz,ent,days); N=[];B=[]
    for k,f in F.items():
        qs=np.unique(np.nanquantile(f[y],[0,.05,.1,.2,.8,.9,.95,1])) 
        for q in qs:
            N.append(f'{k}>={q:.2f}');B.append(f>=q); N.append(f'{k}<={q:.2f}');B.append(f<=q)
    B=np.array(B); keep=(B&y).sum(1)>=.7*y.sum(); B=B[keep]; N=[m for m,k in zip(N,keep) if k]
    f=B.astype(np.float32); tp=(f*y)@f.T; al=f@f.T; F1=2*tp/(al+y.sum()); o=np.argsort(np.triu(F1),axis=None)[::-1]; out=[];used=set(); yr=np.array([d.year for d in days])
    for k in o:
        i,j=divmod(int(k),len(N)); key=(N[i].split('=')[0][:-1],N[j].split('=')[0][:-1])
        if key in used: continue
        used.add(key); m=B[i]&B[j]; out.append((round(float(F1[i,j]),2),N[i],N[j],'hit/rule/actual',*[f'{y_}:{(m&y&(yr==y_)).sum()}/{(m&(yr==y_)).sum()}/{(y&(yr==y_)).sum()}' for y_ in(2025,2026)]))
        if len(out)>=5: break
    return n,int(y.sum()),len(days),out
def shock(_):
    # hourly bars per pair, JST hours
    I=A[(A.r>.18)&(A.r<.212)&A.pair.ne('NASDAQ100')&A.pips.notna()&(A.date<=dt.date(2026,12,10))]
    act={(r.date,r.pair,r.dir) for r in I.itertuples()}; days=[d for d in C if not GAP(d) and d<=dt.date(2026,12,10)]; pairs=[p for p in M1 if p!='NASDAQ100']; off=np.arange(-600,1561,60); res=[]
    V={p:px(p,days,'JST',off) for p in pairs}; atr={p:(DY[p].h-DY[p].l).rolling(20).mean().shift(1).reindex(days).values*mult(p) for p in pairs}
    for k in(1,2,3,4,6,8):
        for h0,h1 in((8,24),(14,24),(15,23),(16,24)):
            cols=[i for i,o in enumerate(off) if h0*60<=o<=h1*60]; Z={p:np.nanmax(np.abs((V[p][:,cols]-V[p][:,[c-k for c in cols]])/atr[p][:,None]),axis=1) for p in pairs}
            SG={p:np.array([np.sign(row[np.nanargmax(np.abs(row))]) if np.isfinite(row).any() else 0 for row in (V[p][:,cols]-V[p][:,[c-k for c in cols]])]) for p in pairs}
            for th in np.arange(.5,2.6,.1):
                R={(d,p,'buy' if SG[p][i]>0 else 'sell') for p in pairs for i,d in enumerate(days) if Z[p][i]>=th}; t=len(R&act); res.append((round(2*t/(len(R)+len(act)),2),f'{k}h move/ATR20>={th:.1f}',f'{h0}-{h1}JST','hit',t,'rule',len(R),'actual',len(act)))
    res.sort(reverse=True); return 'shock',0,0,res[:8]
if __name__=='__main__':
    with Pool(4) as P:
        r=P.map_async(go,[j for j in J if not j[0].startswith('N')],chunksize=1); s=P.apply_async(shock,(0,))
        for n,k,N,o in r.get()+[s.get()]:
            print('\n##',n,k,'/',N); [print('  ',*q) for q in o]
