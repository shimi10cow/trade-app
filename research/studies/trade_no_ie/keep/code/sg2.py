from sg import *
# ATR variants: day boundary x smoothing x incl. current; hourly checks 15-23
def daily(p,tz,off):
    d=M1[p]; k=(d.index.tz_convert(tz)+pd.Timedelta(hours=off)).tz_localize(None).normalize(); g=d.groupby(k).agg(o=('open','first'),h=('high','max'),l=('low','min'),c=('close','last')); g.index=[x.date() for x in g.index]; return g
B={'NY17':('America/New_York',7),'UTC':('UTC',0),'JST0':('Asia/Tokyo',0),'JST7':('Asia/Tokyo',-7),'JST6':('Asia/Tokyo',-6),'LDN0':('Europe/London',0),'NY0':('America/New_York',0)}
def jb(a):
    b,wk=a; o=[]; DD={p:daily(p,*B[b]) for p in PR}
    for sm in('SMA14','Wilder14','HL14','EMA14','SMA15','SMA13'):
        ev=[]
        for p in PR:
            D=DD[p]; D=D[[x.weekday()<5 for x in D.index]] if wk else D
            tr=pd.concat([D.h-D.l,(D.h-D.c.shift()).abs(),(D.l-D.c.shift()).abs()],axis=1).max(axis=1); n=int(sm[-2:])
            a_={'S':lambda:tr.rolling(n).mean(),'W':lambda:tr.ewm(alpha=1/n,adjust=False).mean(),'H':lambda:(D.h-D.l).rolling(n).mean(),'E':lambda:tr.ewm(span=n,adjust=False).mean()}[sm[0]]().shift(1)
            a_=a_[[x.weekday()<5 for x in a_.index]].reindex(days).ffill().values
            js=[int((h-6)*2) for h in range(15,24)]; m=np.stack([V[p][:,j]-V[p][:,j-6] for j in js],1)/a_[:,None]; ev.append((p,m))
        for th in np.arange(.7,1.15,.01):
            f=set()
            for p,m in ev:
                hit=np.abs(m)>=th
                for i in np.where(hit.any(1))[0]: f.add((days[i],p,'buy' if m[i,hit[i].argmax()]>0 else 'sell'))
            tp=len(f&act); o.append((round(2*tp/(len(f)+len(act)),3),tp,len(f),round(float(th),2),b,sm,'平日のみ' if wk else '日曜込み'))
    return sorted(o,reverse=True)
if __name__=='__main__':
    with Pool(4) as P: R=sum(P.map(jb,[(b,w) for b in B for w in(1,0)],chunksize=1),[])
    R.sort(reverse=True); print(*R[:14],sep='\n'); seen={}
    for r in R: seen.setdefault((r[4],r[5]),r)
    print('境界×平滑 最高',[(k,v[:4]) for k,v in list(seen.items())[:12]])
