import pandas as pd,pickle,numpy as np
S,_,_,cal=pickle.load(open('work/ser.pkl','rb'))
for p in('USDJPY','EURUSD','GBPUSD'):
    q=pd.read_parquet(f'px/{p}.parquet'); 
    if p=='USDJPY': print(q.dtypes,q.index[:2],q.head(2),q.tail(2))
    q=q.reset_index() if not isinstance(q.index,pd.RangeIndex) else q
    t=[c for c in q.columns if 'time' in c.lower() or 'date' in c.lower() or c=='index'][0]
    q[t]=pd.to_datetime(q[t],utc=True); q=q.set_index(t).sort_index(); q.columns=[c.lower() for c in q.columns]
    q=q[['open','high','low','close']].astype('float32'); q=q[~q.index.duplicated()]; q.to_pickle(f'work/{p}.pkl')
    s=S[p[:3]+'/'+p[3:]]
    r=q['2026-01-01':]
    for off in(0,2,3):  # server time vs UTC
        dd=r.copy(); dd.index=(dd.index+pd.Timedelta(hours=off)); g=dd.groupby(dd.index.date).agg({'open':'first','high':'max','low':'min','close':'last'})
        j=s.join(g,how='inner'); pip=100 if 'JPY' in p else 1e4
        print(p,'UTC+',off,'n',len(j),'median abs diff pips close/high/low',[(round(float((j[a]-j[b]).abs().median()*pip),1)) for a,b in(('c','close'),('h','high'),('l','low'))],'last',r.index[-1])
