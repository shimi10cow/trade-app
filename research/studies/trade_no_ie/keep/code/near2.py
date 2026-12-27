import io,contextlib,sys
sys.argv=['x']; src=open('long.py').read()
with contextlib.redirect_stdout(io.StringIO()): exec(src.replace("S.to_pickle(","(lambda *_:0)(").replace("pickle.dump((dict(R)","(lambda *_:0)((dict(R)"))
B=S.copy()
def ev(n,L,a=None,b=None):
    tz,a0,b0=SPT[n]; a=a0 if a is None else a; b=b0 if b is None else b; o=[]
    for p,s in {(x[1],x[2]) for x in L}:
        ds=sorted(x[0] for x in L if x[1]==p and x[2]==s); ex=np.array([60 if tz!='NY' and quirk(d) else 0 for d in ds]); u,k0=at_open(p,ts(ds,tz,a+ex)); v,_=at_open(p,ts(ds,tz,b+ex)); co=spr(p,tz,a if s==b_ else b); r=(1 if s==b_ else -1)*(v-u)*mult(p)-co
        o+=[(d,p,s,n,x) for d,x in zip(ds,r) if x==x]
    q=pd.DataFrame(o,columns='date pair dir s net'.split()); q['pl']=[r.net*yen(r) for r in q.itertuples()]; return q
def show(t,q):
    y=np.array([d.year for d in q.date]); w=q.pl; d=q.groupby('date').pl.sum().sort_index().cumsum(); print(f"{t:26s} 件数{len(q):5d} 勝率{(w>0).mean()*100:3.0f} PF{w[w>0].sum()/-w[w<0].sum():.2f} 合計{w.sum()/1e4:+7.1f} 11-18{w[y<2019].sum()/1e4:+6.1f} 19-24{w[(y>2018)&(y<2025)].sum()/1e4:+6.1f} 25-26{w[y>2024].sum()/1e4:+6.1f} DD{(d.cummax().clip(lower=0)-d).max()/1e4:.1f}")
for th in(.7,.8,.9,1.0,1.1): show(f'J 境目{th}',ev('J',{(d,G,s_) for d in C if sJ[d]<=-th}))
for a,b in((0,180),(0,120),(0,240),(-60,180),(60,180)): show(f'J 時刻{a//60}-{b//60}',ev('J',R['J'],a,b))
for n in(10,20,40,60): h_=lag((q>=q.rolling(n).max()).astype(float)); show(f'L {n}日高値',ev('L',{(d,GJ,b_) for d in C if d.day>=25 and h_[d]==1}))
for a,b in((540,960),(540,1080),(480,1020),(600,1020)): show(f'L LDN{a//60}-{b//60}',ev('L',R['L'],a,b))
for th in(4.5,4.8,5.1,5.5,6): show(f'N -{th}%',ev('N',{(d,p,s_) for d in C if m5[d]<=-th for p in(G,Au)}))
for a,b in((840,960),(810,960),(870,960),(840,930),(840,990)): show(f'N2 LDN{a/60}-{b/60}',ev('N2',R['N2'],a,b))
fx=lambda th:{(d,p,s_ if zq[d]>0 else b_) for d in C if abs(zq[d])>=th and d.weekday()<4 for p in(UJ,CH)}
for th in(1.8,2.0,2.2): show(f'H為替 {th}σ',ev('H',fx(th)))
for a,b in((480,1620),(480,1800),(540,1740)): show(f'H為替 JST{a//60}-{b//60}',ev('H',fx(2.0),a,b))
def nas(th,a,b):
    o=[]
    ds=[d for d in C if abs(zq[d])>=th]; e=last(NQ,ts(ds,'NY',a)); x=last(NQ,ts(ds,'NY',b)); q=pd.DataFrame(dict(date=ds,pair=NQ,dir='',s='H')); g=np.where([zq[d]>0 for d in ds],-1,1)*(x/e-1)*1e4; q['pl']=(g-B[B.pair==NQ].cost.mean())*82; return q
for th,a,b in((2,-420,1095),(1.8,-420,1095),(2.2,-420,1095),(2,-300,1095),(2,-420,1019),(2,-420,960),(2,180,1095)): show(f'H NAS {th}σ {a/60:.0f}h→{b/60:.1f}h',nas(th,a,b))
def SS(th,hold=6,t0=8,t1=15):
    o=[]; hh=np.arange(t0-3,t1+1)
    for p in PR:
        V=np.stack([last(p,ts(dS,'LDN',int(h)*60)) for h in hh],1); D=DY[p]; tr=pd.concat([D.h-D.l,(D.h-D.c.shift()).abs(),(D.l-D.c.shift()).abs()],axis=1).max(axis=1); at=tr.rolling(14).mean().shift(1).reindex(dS).ffill().values; m=(V[:,3:]-V[:,:-3])/at[:,None]; hit=np.abs(m)>=th; ii=np.where(hit.any(1))[0]; k=hit[ii].argmax(1); ds=[dS[i] for i in ii]; T0=ts(ds,'LDN',(t0+k)*60); T1=np.minimum(T0+hold*3600,ts(ds,'NY',900)); u,v=last(p,T0),last(p,T1); s=np.sign(m[ii,k]); ok=np.abs(TI[p][np.searchsorted(TI[p],T0-60,side='right')-1]-T0)<1800
        o+=[(d,p,b_ if z>0 else s_,'S',x) for d,z,x,w in zip(ds,s,s*(v-u)*mult(p)-avS[p],ok) if w]
    q=pd.DataFrame(o,columns='date pair dir s net'.split()); q['pl']=[r.net*yen(r) for r in q.itertuples()]; return q
for th in(.8,.85,.88,.9,.92,.95,1.0,1.1): show(f'S {th}倍',SS(th))
for h in(5,7): show(f'S 保有{h}時間',SS(.9,h))
