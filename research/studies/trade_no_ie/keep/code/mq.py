from mo import P,SG,Z,dt,pd,np,tg,ds
from uni import M1
d=dt.date(2025,4,8); k=ds.index(d); t=pd.Timestamp(d).tz_localize('Asia/Tokyo')
A=pd.read_pickle('w25/final.pkl'); print(A[(A.strategy=='M')][['date','pair','lot','pl','r','pips']].to_string())
for p in SG: print(p,[(h,round(P(p,(t+pd.Timedelta(hours=h)).value),1)) for h in range(13,49)])
