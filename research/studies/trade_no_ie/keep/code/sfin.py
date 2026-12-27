from sldn import *
IDX={p:M1[p].index.as_unit('ns').asi8 for p in PR}; CL={p:M1[p].close.values for p in PR}
def P(p,t): return CL[p][np.searchsorted(IDX[p],(t.as_unit('ns')-pd.Timedelta(minutes=1)).value,side='right')-1]
def trade(k,h,hold=6,cap=('America/New_York',15)):
    d,p,s=k; t=(pd.Timestamp(d)+pd.Timedelta(hours=h)).tz_localize('Europe/London'); e=t+pd.Timedelta(hours=hold)
    if cap: e=min(e,(pd.Timestamp(d)+pd.Timedelta(hours=cap[1])).tz_localize(cap[0]))
    return (1 if s=='buy' else -1)*(P(p,e)-P(p,t))*(100 if p.endswith('JPY') else 10000)
SPR={'EUR/USD':1.6,'GBP/USD':2.4,'AUD/USD':2.2,'USD/JPY':2.2,'USD/CHF':2.1,'EUR/JPY':2.8,'GBP/JPY':3.6,'EUR/GBP':1.6,'EUR/AUD':2.8}
BEST=fire('LDN',atr('NY16','TR'),8,15,.92)
if __name__=='__main__':
    for bn in('NY16','NY15','JST6','NY17'):
        a=atr(bn,'TR'); f=fire('LDN',a,8,15,.92); k=set(f)&{x for x in act if act[x]==act[x]}
        for hold in(5,6,7):
            for cap in(None,('America/New_York',15),('America/New_York',16),('America/New_York',14),('Europe/London',20),('Europe/London',21)):
                e=np.array([abs(trade(x,f[x][0],hold,cap)-SPR[x[1]]-act[x]) for x in k])
                if hold==6 or cap is None: print(bn,hold,cap,'±3',(e<3).sum(),'±5',(e<5).sum(),len(e)) if bn=='NY16' or (hold==6 and cap==('America/New_York',15)) else None
    f=BEST; fa=fire('LDN',atr('NY16','TR'),8,15,.5); print('的中',len(set(f)&set(act)),'発火',len(f),'実際',len(act)); print('余分',[(str(k[0]),k[1],round(f[k][1],3)) for k in sorted(set(f)-set(act))]); 
    a=atr('NY16','TR')
    for k in sorted(set(act)-set(f)):
        i=days.index(k[0]); m=[abs(L['LDN'][k[1]][i,list(hs).index(h)]-L['LDN'][k[1]][i,list(hs).index(h)-3])/a[k[1]][i] for h in range(8,16)]; print('漏れ',k[0],k[1],round(max(m),3))
    for x in sorted(set(f)&set(act)):
        z=trade(x,f[x][0])-SPR[x[1]]
        if act[x]==act[x] and abs(z-act[x])>=5: print('値幅ずれ',x[0],x[1],round(act[x]),round(z),'入',f[x][0],{h:round(trade(x,h)-SPR[x[1]]) for h in range(8,16)})
