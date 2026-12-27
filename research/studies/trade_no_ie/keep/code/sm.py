from s1 import *
A_=pd.read_pickle('w25/final.pkl'); Sx=A_[(A_.strategy=='S')&(A_.date<=L_)]; ac={(r.date,r.pair,r.dir):r.pips for r in Sx.itertuples()}
M={}
for p in PR:
    at=tr(p).rolling(14).mean().shift(1).reindex(days).values*mult(p); v=V[p]
    for i,d in enumerate(days):
        if d.weekday() not in(1,2,3): continue
        m=[(v[i,h+8]-v[i,h+5])/at[i] for h in range(15,24)]; M[d,p]=(m,at[i],v[i],cap[i])
best=lambda m,s:max((x if s=='buy' else -x,h) for x,h in zip(m,range(15,24)) if x==x)
th=.91; fire={}
for (d,p),(m,at,v,c) in M.items():
    k=[h for h,x in zip(range(15,24),m) if abs(x)>=th]
    if k: fire[d,p,'buy' if m[k[0]-15]>0 else 'sell']=k[0]
print('境目',th,'発火',len(fire),'的中',len(set(fire)&set(ac)))
print('空振り',[(str(d),p,s,round(best(M[d,p][0],s)[0],3),best(M[d,p][0],s)[1]) for d,p,s in sorted(set(fire)-set(ac))])
print('届かず入った',[(str(d),p,s,(round(best(M[d,p][0],s)[0],3),best(M[d,p][0],s)[1]) if (d,p) in M else 'no data') for d,p,s in sorted(set(ac)-set(fire))])
allm=np.array([max(abs(x) for x in m if x==x) for m,*_ in M.values() if any(x==x for x in m)]); got=np.array([max(abs(x) for x in M[k][0] if x==x) if (k:=(d,p)) in M else np.nan for d,p,s in ac])
for lo,hi in((.8,.85),(.85,.88),(.88,.91),(.91,.94),(.94,1),(1,9)): print(lo,hi,'全体',((allm>=lo)&(allm<hi)).sum(),'実際に取引',((got>=lo)&(got<hi)).sum())
# worst excursion & alternate entry hour for the big mismatches
for k,pp in ac.items():
    d,p,s=k
    if k not in fire or (d,p) not in M or pp!=pp: continue
    m,at,v,c=M[d,p]; sg=1 if s=='buy' else -1; f=lambda h:sg*(v[min(c,h*60+360)//60+8]-v[h+8])-2.3
    if abs(f(fire[k])-pp)>=9: print(str(d),p,s,'実際',round(pp,1),'発火',fire[k],'計算',round(f(fire[k])),'他の時刻',[(h,round(f(h)),round(sg*m[h-15],2)) for h in range(15,24) if abs(f(h)-pp)<4])
