from sg import *
import sg2
Bn={'NY16':('America/New_York',8),'NY17':('America/New_York',7),'NY15':('America/New_York',9),'UTC':('UTC',0),'JST6':('Asia/Tokyo',-6),'JST7':('Asia/Tokyo',-7)}
o=[]
for bn,(tz,of) in Bn.items():
    D_={p:sg2.daily(p,tz,of) for p in PR}
    for md in('SMA14','HL14','close14','SMA20','Wilder14'):
        n=int(md[-2:]); 
        for step,cl_h in((1,0),(.5,0)):
          for t0 in(15,16):
            ev=[]
            for p in PR:
                D=D_[p]; D=D[[x.weekday()<5 for x in D.index]]; tr=pd.concat([D.h-D.l,(D.h-D.c.shift()).abs(),(D.l-D.c.shift()).abs()],axis=1).max(axis=1)
                a={'SMA':tr.rolling(n).mean(),'HL':(D.h-D.l).rolling(n).mean(),'close':D.c.diff().abs().rolling(n).mean(),'Wilder':tr.ewm(alpha=1/n,adjust=False).mean()}[md[:-2]].shift(1).reindex(days).ffill().values
                js=[int((h-6)*2) for h in np.arange(t0,23.01,step)]
                ev.append((p,np.stack([V[p][:,j]-V[p][:,j-6] for j in js],1)/a[:,None]))
            for th in np.arange(.7,2.2,.01):
                f=set()
                for p,m in ev:
                    hit=np.abs(m)>=th
                    for i in np.where(hit.any(1))[0]: f.add((days[i],p,'buy' if m[i,hit[i].argmax()]>0 else 'sell'))
                tp=len(f&act); o.append((round(2*tp/(len(f)+len(act)),3),tp,len(f),round(float(th),2),bn,md,step,t0))
o.sort(reverse=True); print(*o[:10],sep='\n')
# the 4 unexplained: strongest 3h (and other window) move anywhere in the day
S_=[(dt.date(2025,11,25),'GBP/USD'),(dt.date(2026,2,5),'EUR/GBP'),(dt.date(2026,12,10),'EUR/USD'),(dt.date(2026,12,10),'GBP/USD')]
for d,p in S_:
    r=S[(S.date==d)&(S.pair==p)].iloc[0]; at=N[p,'atr14'][days.index(d)]; c=M1[p].close; s=1 if r.dir=='buy' else -1
    t0=pd.Timestamp(d).tz_localize('Asia/Tokyo'); g_=[(c.asof((t0+pd.Timedelta(hours=h)).tz_convert('UTC')-pd.Timedelta(minutes=1))) for h in np.arange(-6,42,1)]; hs=np.arange(-6,42); g_=np.array(g_)
    mv={k:[(round(s*(g_[i]-g_[i-k])/at,2),int(hs[i])) for i in range(k,len(hs))] for k in(1,2,3,4,6)}; print(d,p,r.dir,'pips',round(r.pips,1),{k:max(v) for k,v in mv.items()})
    fit=[(int(hs[i]),int(hs[j])) for i in range(len(hs)) for j in range(i+1,len(hs)) if abs(s*(g_[j]-g_[i])*10000-2-r.pips)<2 and j-i==6]; print('   6時間保有で合う入口時刻',fit)
