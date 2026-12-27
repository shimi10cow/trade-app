import os, json
src=open('/home/user/trade-app/research/studies/entry_review/cand_v7.py').read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
import pandas as pd, numpy as np
ts=lambda t: pd.Timestamp(int(t)*60,unit='s').strftime('%Y-%m-%d %H:%M')
A={(e['te'],e['v']):e for e in json.load(open('results/wide_dbw/wide.json'))}
for l in open('results/db_against_turn.jsonl'):
    x=json.loads(l)
    if x['turned'] or not (WIN[0][1]<=x['te']<WIN[-1][2]): continue
    e=A[(x['te'],x['v'])]; v=e['v']; t=e['t0']
    os.environ['DBN']='3'; globals()['DBN']=3
    L=dbneck(v,t); print('入り',ts(e['te']),'買い' if v>0 else '売り','値段',e['px'],'mfe',round(e['mfe'],2))
    for p,k in L:
        _,rr,dd,ta,tb=k.split('|'); print('  ネック',round(p,5),'谷1',ts(int(ta)),'谷2',ts(int(tb)),rr,dd)
        kb=HJ.searchsorted(int(tb)); br=[k for k in range(kb+1,len(Hc)) if v*(Hc[k]-p)>0][0]; print('  ネック抜け',ts(HJ[br]),'入りまで',round((t-HJ[br])/1440,1),'日')
    k1=T4.searchsorted(t,'right')-1; print('  4H ダウ（直近 3 つ）',[(ts(S4[k][0]),[round(float(z),5) if isinstance(z,(float,np.floating)) else z for z in S4[k][1:]]) for k in range(max(0,k1-2),k1+1)])
