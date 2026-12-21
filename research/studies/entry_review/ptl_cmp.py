import sys,json,itertools,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_fit2.py').read().split('res=[]')[0])
for l,s,te in sorted(P,key=lambda x:x[2]):
    if l['tf'] not in ('H4','D1'): continue
    a=auto2(s,te,('H4',),60*1440,2*1440,0.1,'touch',True,False)
    u=sorted([l['t1'],l['t2']])
    print(f"{'買' if s>0 else '売'} 引いた{f(te)} あなた: {f(u[0])} → {f(u[1])} | 自動: {f(a['ta']) if a else '-'} → {f(a['tb']) if a else '-'}{' (割れ)' if a and a['br'] else ''} | {'一致' if ok(l,a,te) else 'ちがう'}")
