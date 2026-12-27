import json,datetime,sys,numpy as np,pandas as pd
sys.path.insert(0,'.'); from rvlib import server_to_jst_min
m=pd.read_pickle('EURUSD_long_server.pkl'); FR={}
for tf,rule in (('H1','1h'),('H4','4h')):
    Y=m.resample(rule).agg({'h':'max','l':'min','c':'last'}).dropna(); J=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index)))
    pc=Y.c.shift(); A=pd.concat([Y.h-Y.l,(Y.h-pc).abs(),(Y.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values; FR[tf]=(J,A)
P={tf:json.load(open(f'review/data/dow_EURUSD_{tf}.json'))['piv'] for tf in ('H1','H4')}
lab={(1,2):'良',(2,2):'悪',(2,3):'悪',(4,4):'怖',(5,2):'悪',(6,1):'良',(7,1):'悪',(8,1):'悪',(8,4):'悪',(9,2):'悪',(9,3):'悪',(14,1):'悪'}
for i,x in enumerate(json.load(open('review/data/check_EURUSD.json'))['look'],1):
    if i not in (1,2,3,4,5,6,7,8,9,14,18): continue
    for q in x['lns']:
        tf=q['tf']; J,A=FR[tf]; g=lambda t:J.searchsorted(t,'right')-1; a,b=g(q['ta']),g(q['tb']); s=1 if q['pb']>q['pa'] else -1
        btw=[r for r in P[tf] if r[1]==(-1 if s>0 else 1) and q['ta']<r[2]<q['tb']]
        d=[s*(r[3]-(q['pa']+(q['pb']-q['pa'])*(g(r[2])-a)/(b-a)))/A[g(r[2])] for r in btw]
        tch=sum(1 for v in d if v<=0.5)
        print(i,q['n'],tf,lab.get((i,q['n']),'良'),'本数',b-a,'間',len(btw),'触れる',tch,'内側',[round(v,1) for v in d])
