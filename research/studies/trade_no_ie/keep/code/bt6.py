from bt5 import *
lw={max(d for d in v if d.weekday()==2) for v in mon.values() if len(v)>5}; gx=set()
for y in Y[:-1]:
    for m in range(1,13):
        for q in(10,15,20,25):
            t=dt.date(y,m,q)
            while t.weekday()>4 or t in JP: t-=dt.timedelta(1)
            gx.add(t)
if __name__=='__main__':
    run('A2 最終水曜(五十日除く)','USDJPY',1,lw-gx,LD,540,1260,2.1); run('最終水曜 全部','USDJPY',1,lw,LD,540,1260,2.1)
    EA=(D['EURAUD'].pct_change(2)*100).shift(1); E5=(D['EURUSD'].pct_change(5)*100).shift(1)
    run('K2 ユロ円売(仮条件)','EURJPY',-1,{d for d in C if E5.get(d,0)>=.7 and EA.get(d,0)>=.29},NYT,60,420,3.1)
    tot=[]
    CC={**c,'EURAUD':2.8}
    for p in [q for q in P if q!='NAS100USD']:
        # daily TR from hourly grid NY-day
        g=np.stack([px(p,W,JS,h*60) for h in range(6,31)],1)*P[p]; hi,lo=np.nanmax(g,1),np.nanmin(g,1); at=pd.Series(hi-lo).rolling(14).mean().shift(1).values*1.06
        cp=pd.DatetimeIndex([pd.Timestamp(d)+pd.Timedelta(hours=15) for d in W]).tz_localize(NYT).tz_convert(JS).tz_localize(None); caph=((cp-pd.DatetimeIndex(W)).total_seconds()/3600).astype(int).values
        for i,d in enumerate(W):
            if d<C[0] or d>C[-1] or d.weekday() not in(1,2,3): continue
            for h in range(15,24):
                j=h-6; m=g[i,j]-g[i,j-3]
                if abs(m)>=.9*at[i]:
                    e=min(h+6,caph[i]); tot.append((d,p,np.sign(m)*(g[i,e-6]-g[i,j])-CC[p])); break
    z=pd.DataFrame(tot,columns=['d','p','x']).dropna(); z['y']=[a.year for a in z.d]
    print(z.groupby('y').x.agg(['size','mean','sum']).round(1).T.to_string()); 
    for n,q in(('2012-24',z[z.y<2025]),('2025-26',z[z.y>=2025])): dd=q.groupby('d').x.sum(); print(n,len(q),round(q.x.mean(),2),'日単位t',round(dd.mean()/dd.std()*len(dd)**.5,2)); print(q.groupby('p').x.agg(['size','mean']).round(1).T.to_string())
