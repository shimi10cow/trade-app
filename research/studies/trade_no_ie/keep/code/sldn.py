from sg import *
import sg2
AS=A[A.strategy=='S']; days=[d for d in DY['EUR/USD'].index if dt.date(2025,1,1)<=d<=dt.date(2026,12,11) and d.weekday() in(1,2,3)]; act={(r.date,r.pair,r.dir):r.pips for r in AS.itertuples() if r.date<=dt.date(2026,12,11)}
hs=np.arange(4,24); VV={}
def vv(tz):
    o={}
    for p in PR:
        t=pd.DatetimeIndex([pd.Timestamp(d)+pd.Timedelta(hours=int(h)) for d in days for h in hs]).tz_localize(tz).tz_convert('UTC'); c=M1[p].close; o[p]=c.values[np.searchsorted(c.index.as_unit('ns').asi8,(t.as_unit('ns')-pd.Timedelta(minutes=1)).asi8,side='right')-1].reshape(len(days),len(hs))
    return o
L={'LDN':vv('Europe/London'),'NY':vv('America/New_York')}
def atr(bn,md,n=14):
    tz,of=dict(NY16=('America/New_York',8),NY17=('America/New_York',7),LDN0=('Europe/London',0),UTC=('UTC',0),JST6=('Asia/Tokyo',-6),NY15=('America/New_York',9),LDN22=('Europe/London',2),CET0=('Europe/Berlin',0))[bn]; o={}
    for p in PR:
        D=sg2.daily(p,tz,of); D=D[[x.weekday()<5 for x in D.index]]; tr=pd.concat([D.h-D.l,(D.h-D.c.shift()).abs(),(D.l-D.c.shift()).abs()],axis=1).max(axis=1); o[p]=((D.h-D.l) if md=='HL' else tr).rolling(n).mean().shift(1).reindex(days).ffill().values
    return o
def fire(tz,a,t0,t1,th):
    f={}
    for p in PR:
        ix=[list(hs).index(h) for h in range(t0,t1+1)]; m=np.stack([L[tz][p][:,j]-L[tz][p][:,j-3] for j in ix],1)/a[p][:,None]; hit=np.abs(m)>=th
        for i in np.where(hit.any(1))[0]: k=hit[i].argmax(); f[days[i],p,'buy' if m[i,k]>0 else 'sell']=(t0+int(k),float(abs(m[i,k])))
    return f
if __name__=='__main__':
    o=[]
    for bn in('NY16','NY17','LDN0','UTC','JST6','NY15','LDN22','CET0'):
        for md in('TR','HL'):
            for n in(14,20):
                a=atr(bn,md,n)
                for tz,t0s,t1s in(('LDN',(7,8,9),(14,15,16)),('NY',(4,),(9,10,11))):
                    if tz=='NY': t0s=(7,)
                    for t0 in t0s:
                        for t1 in t1s:
                            for th in np.arange(.84,1.03,.01): f=fire(tz,a,t0,t1,th); tp=len(set(f)&set(act)); o.append((round(2*tp/(len(f)+len(act)),3),tp,len(f),len(act),round(float(th),2),bn,md,n,tz,t0,t1))
    o.sort(reverse=True); print(*o[:12],sep='\n')
    r=o[0]; a=atr(*r[5:8]); f=fire(r[8],a,r[9],r[10],r[4]); g=fire(r[8],a,r[9],r[10],.6)
    print('余分',[(str(k[0]),k[1],f[k]) for k in sorted(set(f)-set(act))]); print('漏れ',[(str(k[0]),k[1],k[2]) for k in sorted(set(act)-set(f))])
