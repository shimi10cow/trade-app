from trig import *; import pickle,itertools
A=pickle.load(open('w25/lab2.pkl','rb')); L_=dt.date(2026,12,10)
I=A[(A.strategy=='S')&A.pips.notna()&(A.date<=L_)]; act={(r.date,r.pair,r.dir):r.pips for r in I.itertuples()}
days=[d for d in C if not GAP(d) and d<=L_]; PR=[p for p in M1 if p!='NASDAQ100']; off=np.arange(-480,2400,60); V={p:px(p,days,'JST',off) for p in PR}
cap=np.array([int((pd.Timestamp(d)+pd.Timedelta(hours=15)).tz_localize(TZ['NY']).tz_convert(TZ['JST']).tz_localize(None).timestamp()-pd.Timestamp(d).timestamp())//60 for d in days])
def tr(p): h,l,c=DY[p].h,DY[p].l,DY[p].c.shift(1); return pd.concat([h-l,(h-c).abs(),(l-c).abs()],axis=1).max(axis=1)
def go(a):
    nm,n,k,t0,t1=a; out=[]
    U={p:(tr(p).rolling(n).mean() if nm=='ATR' else (DY[p].c.diff().rolling(n).std()) if nm=='SD' else (DY[p].c*.01)).shift(1).reindex(days).values*mult(p) for p in PR}
    for th in np.arange(.5,1.5,.05) if nm!='PCT' else np.arange(.3,1.3,.05):
        F={}
        for p in PR:
            v=V[p]; cs=[i for i,o in enumerate(off) if t0*60<=o<=t1*60]; mv=(v[:,cs]-v[:,[c-k for c in cs]])/U[p][:,None]; hit=np.abs(mv)>=th
            for i in np.where(hit.any(1))[0]:
                j=int(hit[i].argmax()); s=np.sign(mv[i,j]); e=min(cap[i],off[cs[j]]+360); 
                if e<=off[cs[j]]: continue
                F[(days[i],p,'buy' if s>0 else 'sell')]=(s*(v[i,list(off).index(e)]-v[i,cs[j]]),off[cs[j]])
        q=set(F)&set(act); g=sum(abs(F[x][0]-act[x]-2.4)<2.2 for x in q); out.append((round(2*len(q)/(len(F)+len(act)),3),len(q),len(F),g,nm,n,k,t0,t1,round(float(th),2)))
    return max(out),max(out,key=lambda q:q[3]/(len(act)+q[2])),out
if __name__=='__main__':
    J_=[(nm,n,k,t0,t1) for nm,n in(('ATR',5),('ATR',10),('ATR',14),('ATR',20),('SD',20),('PCT',0)) for k in(2,3,4,5,6) for t0 in(9,14,15,16,17) for t1 in(23,24,25)]
    with Pool(4) as P: r=P.map(go,J_,chunksize=4)
    a=sorted((x[0] for x in r),reverse=True)[:8]; b=sorted((x[1] for x in r),key=lambda q:-q[3]/(len(act)+q[2]))[:8]
    print('F1,tradehit,rule,pipsmatch'); [print(*q) for q in a]; print(); [print(*q) for q in b]
    # entry hour identified given exit rule
    H=collections.Counter(); HL=collections.Counter(); unm=[]
    for r_ in I.itertuples():
        i=days.index(r_.date) if r_.date in days else None
        if i is None: continue
        v=V[r_.pair][i]; s=1 if r_.dir=='buy' else -1; at=tr(r_.pair).rolling(14).mean().shift(1).get(r_.date)*mult(r_.pair); c_=[]
        for t in range(540,1621,60):
            x=min(cap[i],t+360); a=(t+480)//60
            if x<=t: continue
            z=s*(v[(x+480)//60]-v[a])-r_.pips
            if .3<z<4.6: c_.append((round(s*(v[a]-v[a-3])/at,2),t//60,round(z,1)))
        c_=[q for q in c_ if q[0]>.5]
        if c_: 
            m=max(c_); H[m[1]]+=1; 
        else: unm.append((S_(r_.date),r_.pair,r_.dir,round(r_.pips)))
    print('entry hour JST',sorted(H.items()),'matched',sum(H.values()),'unmatched',len(unm),unm)
