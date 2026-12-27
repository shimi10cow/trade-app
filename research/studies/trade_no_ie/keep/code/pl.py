import io,contextlib,pickle
with contextlib.redirect_stdout(io.StringIO()): exec(open('bt.py').read())
def pb(k,p,dset,pool,*a):
    ev=R[k]; ds=set(ev.d); q=run(p,[d for d in pool if d not in ds],*a); e=ev[ev.y<2026]; q=q[[d.year<2026 for d in q.d]]
    df=e.gross.mean()-q.gross.mean(); t=df/(e.gross.var()/len(e)+q.gross.var()/len(q))**.5
    w=lambda s:s.clip(s.quantile(.02),s.quantile(.98)).mean()
    print(f'{k}: event gross {e.gross.mean():+.2f} (median {e.gross.median():+.2f}, 2%winsor {w(e.gross):+.2f}) | other days {q.gross.mean():+.2f} (n{len(q)}) diff {df:+.2f} t {t:+.2f} | worst {e.net.min():.0f} best {e.net.max():.0f} net ex-top5 {e.net.sort_values()[:-5].mean():+.2f}')
K=list(R); nf=[d for d in W]
pb(K[0],'USDJPY',0,nf,T,-55,590,1,2.1,None,425); pb(K[1],'USDJPY',0,nf,T,425,590,1,2.1); pb(K[2],'USDJPY',0,nf,T,595,900,-1,2.4,40)
pb(K[3],'EURUSD',0,nf,N,60,420,-1,1.5); pb(K[4],'GBPUSD',0,nf,N,60,420,-1,2.4); pb(K[5],'EURUSD',0,nf,N,600,660,-1,1.5); pb(K[6],'GBPUSD',0,nf,N,600,660,-1,2.2)
pb(K[8],'USDJPY',0,nf,T,480,660,-1,2.2); pb(K[9],'USDJPY',0,nf,T,1080,1320,1,2.2); pb(K[10],'USDJPY',0,nf,T,600,720,-1,2.2); pb(K[11],'USDJPY',0,nf,T,1110,1260,1,2.2)
q=R[K[0]]; print(q.sort_values('net').iloc[[0,1,2,-5,-4,-3,-2,-1]][['d','net']].to_string())
m=[d.weekday()==0 for d in q.d]; print('A Mon',q[m].net.mean(),'nonMon',q[[not v for v in m]].net.mean())
# calendar portfolio
f=pd.concat([R[k].assign(k=k) for k in K if k!=K[1] and not k.startswith('J')]); mth=f.groupby([f.d.map(lambda d:(d.year,d.month))]).net.sum(); print('portfolio pips/month mean',mth.mean(),'neg months',(mth<0).mean(),'worst',mth.min(),len(mth)); print(f.groupby('y').net.sum().round().to_dict())
