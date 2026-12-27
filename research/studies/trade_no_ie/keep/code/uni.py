import pandas as pd,numpy as np,glob,pickle,datetime as dt,collections,json
NM={'NASDAQ100':'NAS100USD'}; code=lambda p:NM.get(p,p.replace('/',''))
PA=['USD/JPY','EUR/USD','GBP/USD','AUD/USD','USD/CHF','EUR/JPY','GBP/JPY','EUR/GBP','EUR/AUD','NASDAQ100']
M1={}
for p in PA:
    d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f'oa/{code(p)}_*'))]).drop_duplicates('time').sort_values('time'); d.index=pd.to_datetime(d.time,unit='s',utc=True); M1[p]=d[['open','high','low','close']]
# server-day (NY close) daily bars
DY={}
for p,d in M1.items():
    k=(d.index.tz_convert('America/New_York')+pd.Timedelta(hours=7)).tz_localize(None).date; g=d.groupby(k).agg(o=('open','first'),h=('high','max'),l=('low','min'),c=('close','last'),n=('open','size')); DY[p]=g[[x.weekday()<5 for x in g.index]]
a=pd.read_csv('w25/trades.csv').assign(yr=2025); b=pd.read_csv('work/trades.csv').assign(yr=2026); b['date']=b.date.str[:10]
A=pd.concat([a,b],ignore_index=True); A['date']=pd.to_datetime(A.date).dt.date; A['r']=A.lot/A.day_start_balance*1e6
# marker recovery
cal=[x.date() for x in pd.bdate_range('2024-10-15','2025-12-31') if x.date() not in(dt.date(2024,12,25),dt.date(2025,1,1),dt.date(2025,12,25))]
ch=pickle.load(open('w25/ch.pkl','rb')); mk=collections.Counter(); see=collections.Counter(); agree=[0,0]
for o in ch:
    t=cal.index(dt.date(2025,*o['d'])); p=o['pair']; D=DY[p]
    for k,z in enumerate(o['C']):
        if z and z[3]-z[2]>6 and cal[t-k] in D.index: agree[int((D.c[cal[t-k]]>D.o[cal[t-k]])==z[4])]+=1
    for s,k,y,_ in o['M']: mk[(cal[t-int(round(k))],p,{'B':'buy','S':'sell'}[s])]+=1
    for k in range(44): see[(p,cal[t-k])]+=1
led={(r.date,r.pair,r.dir) for r in A.itertuples()}
new=sorted(k for k,n in mk.items() if k not in led and k[0].year==2025 and n>=2)
if __name__=='__main__':
    print('candle colour agree w/ OANDA',agree); 
    print('ledger days seen by marker',np.mean([(r.date,r.pair,r.dir) in mk for r in A[(A.yr==2025)&A.pair.notna()].itertuples() if see[(r.pair,r.date)]>1]))
    g=collections.defaultdict(list)
    for d,p,s in new: g[d].append(p.replace('/','')+('+' if s=='buy' else '-'))
    for d in g: print(d,d.strftime('%a'),g[d])
    print('coverage of gap days',{p:sum(see[(p,d)]>0 for d in cal if dt.date(2025,2,28)<=d<=dt.date(2025,4,1)) for p in PA})
    print(A[A.pair.isna()][['no','yr','date','pl']].query('yr==2025').groupby('date').size().to_dict())
    pickle.dump((A,M1,DY,mk,see,new),open('w25/uni.pkl','wb'))
    for p in PA:
        for s in('buy','sell'):
            q=A[(A.pair==p)&(A.dir==s)]; h={}
            for y in(2025,2026):
                v,c=np.unique((q[q.yr==y].r.dropna()*100).round().astype(int),return_counts=True); h[y]=dict(zip(v.tolist(),c.tolist()))
            print(p,s,h)
