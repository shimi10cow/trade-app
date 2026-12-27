import pandas as pd,numpy as np,collections
x=pd.read_pickle('work/xf.pkl'); PX={p:pd.read_pickle(f'work/{p}.pkl')['2025-12-20':].open for p in('USDJPY','EURUSD','GBPUSD')}
END=pd.Timestamp('2026-08-11').date()
def at(p,d,tz,mins):
    s=PX[p]; t=(pd.Timestamp(d)+pd.to_timedelta(np.atleast_1d(mins),unit='m')).tz_localize(tz,nonexistent='shift_forward',ambiguous=True); k=np.clip(s.index.searchsorted(t.tz_convert('UTC')),0,len(s)-1)
    v=s.values[k].astype(float); v[np.abs((s.index[k]-t).total_seconds())>900]=np.nan; return v
def fine(n,p,y,tz,e0,x0,w=8):
    m=100 if 'JPY' in p else 1e4; a=np.arange(e0-w,e0+w+1);b=np.arange(x0-w,x0+w+1); sg=np.where(y.dir=='buy',1,-1)
    A=np.array([at(p,d,tz,a) for d in y.date])*m;B=np.array([at(p,d,tz,b) for d in y.date])*m
    r=[]
    for i in range(len(a)):
        for j in range(len(b)):
            e=sg*(B[:,j]-A[:,i])-y.pips.values; c=np.nanmedian(e); r.append((round(np.nanmedian(np.abs(e-c)),2),a[i]/60,b[j]/60,round(c,2),round(np.nanmean(np.abs(e-c)<1),2)))
    r.sort(); f=lambda h:f'{int(round(h*60))//60}:{int(round(h*60))%60:02d}'; q=r[0]
    e=sg*(np.array([at(p,d,tz,[round(q[2]*60)])[0] for d in y.date])-np.array([at(p,d,tz,[round(q[1]*60)])[0] for d in y.date]))*m-q[3]
    print(n,p,tz,len(y),'err',q[0],'entry',f(q[1]),'exit',f(q[2]),'cost',q[3],'hit<1pip',q[4],'| misses (date,actual,model):',[(str(d)[5:],round(ac,1),round(float(mo),1)) for d,ac,mo in zip(y.date,y.pips,e) if not abs(ac-mo)<1.5])
z=x[[d<=END for d in x.date]]
s=lambda f,p,q='pl==pl':z[(z.fam.str.startswith(f))&(z.pair==p)].query(q)
JST,LDN='Asia/Tokyo','Europe/London'
fine('A',"USDJPY",s('A','USD/JPY'),JST,-55,590); fine('B',"USDJPY",s('B','USD/JPY'),JST,595,900)
fine('C',"EURUSD",s('C','EUR/USD'),LDN,360,720); fine('C',"GBPUSD",s('C','GBP/USD'),LDN,360,720); fine('D',"GBPUSD",s('D','GBP/USD','r>.08'),LDN,600,960)
fine('F',"EURUSD",s('F','EUR/USD'),LDN,900,960); fine('F',"GBPUSD",s('F','GBP/USD'),LDN,900,960); fine('J',"GBPUSD",s('J','GBP/USD'),LDN,300,480); fine('H',"USDJPY",s('H','USD/JPY'),LDN,0,1260)
print('--G greedy');
for tz in(JST,LDN):
  for dr in('buy','sell'):
    y=s('G','USD/JPY').query('dir==@dr').reset_index(drop=True); g=np.arange(-720,1800,30); M=np.array([at('USDJPY',d,tz,g) for d in y.date])*100; sg=1 if dr=='buy' else -1
    left=set(range(len(y)))
    for rd in range(6):
        best=None
        for i in range(len(g)):
            for j in range(i+1,len(g)):
                e=sg*(M[:,j]-M[:,i])-y.pips.values-2.2; h=[k for k in left if abs(e[k])<.9]
                if best is None or len(h)>len(best[0]): best=(h,g[i]/60,g[j]/60)
        print(tz,dr,len(left),'combo',best[1],'->',best[2],'n',len(best[0]),[str(y.date[k])[5:] for k in best[0]]); left-=set(best[0])
        if len(best[0])<3: break
