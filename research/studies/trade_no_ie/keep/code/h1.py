from uni import M1,DY
import pandas as pd,numpy as np,datetime as dt
A=pd.read_pickle('w25/final.pkl'); g=A[(A.strategy=='H')&(A.pair=='NASDAQ100')].copy().reset_index(drop=True)
d=M1['NASDAQ100']; ix=d.index.as_unit('ns').asi8; c=d.close.values
print('データ末尾',d.index[-1],'行数',len(d)); uj=DY['USD/JPY'].c; g['uj']=[uj.asof(x) for x in g.date]; g['y']=g.pl/g.lot/g.uj
SH=lambda x: dt.date(2025,3,10)<=x<=dt.date(2025,3,28) or dt.date(2026,3,9)<=x<=dt.date(2026,3,27)
def T(x,tz,m): return (pd.Timestamp(x)+pd.Timedelta(minutes=int(m))).tz_localize(tz).tz_convert('UTC')
def pr(t):
    q=t.as_unit('ns').value; i=np.searchsorted(ix,q-60*10**9,side='right')-1; return c[i],(q-ix[i])/6e10
g['s']=np.where(g.dir=='buy',1,-1); summer=np.array([T(x,'America/New_York',720).hour==16 for x in g.date])
g['e8']=[pr(T(x,'Asia/Tokyo',480+60*SH(x)))[0] for x in g.date]; g['gap']=[pr(T(x,'Asia/Tokyo',480+60*SH(x)))[1] for x in g.date]
rows=[]
for r,su in zip(g.itertuples(),summer):
    o=[]
    for nm,tz,m in(('NY15','America/New_York',900),('NY15:55','America/New_York',955),('NY16','America/New_York',960),('NY16:15','America/New_York',975),('NY17','America/New_York',1020),('NY18:05','America/New_York',1085),('NY20','America/New_York',1200)):
        p,_=pr(T(r.date,tz,m)); o.append(round(r.s*(p-r.e8)))
    t0=T(r.date,'Asia/Tokyo',480+60*SH(r.date)).as_unit('ns').value; i0=np.searchsorted(ix,t0); i1=np.searchsorted(ix,t0+30*3600*10**9); q=r.s*(c[i0:i1]-r.e8)
    rows.append((str(r.date)[2:],'月火水木金'[r.date.weekday()],'夏' if su else '冬',r.dir[0],r.lot,round(r.e8),round(r.gap),round(r.y),*o,'最小',round(q.min()),'最大',round(q.max())))
print(pd.DataFrame(rows,columns='日 曜 季 向 lot 入値 古さ分 実際 NY15 NY15:55 NY16 NY16:15 NY17 NY18:05 NY20 a 最小 b 最大'.split()).drop(columns=['a','b']).to_string())
g.to_pickle('w25/hn.pkl')
