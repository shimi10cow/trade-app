"""Match of auto propulsion lines (a ptl file) with the user's propulsion lines, and the break frequency."""
import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
exec(open(f'{SP}/long20/envtype.py').read().split("TFM={")[0])
PT=json.load(open(sys.argv[1])); TFS=sys.argv[2].split(',')
O=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if not o.get('del')]
EV=sorted([(o['t1'],{'tu':1,'td':-1,'tn':0}[o['type']]) for o in O if o['type'] in('tu','td','tn')])
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
val=lambda r,t:r[3]+(r[5]-r[3])/(r[4]-r[2])*(t-r[2])
for tf in TFS:
    U=[]
    for u in O:
        if u['type']!='t' or u.get('tf')!=tf: continue
        (t1,p1),(t2,p2)=sorted([(u['t1'],u['p1']),(u['t2'],u['p2'])]); side=1 if p2>p1 else -1; rt=max(u.get('rt') or t2,t2)
        if uview(rt)==side: U.append((t1,p1,t2,p2,side))
    hit=0
    for t1,p1,t2,p2,side in U:
        tol=(0.3 if tf=='H4' else 0.2)*a4(t2)
        if any(r[6]==side and r[2]<=t2+1440 and abs(val(r,t1)-p1)<=tol and abs(val(r,t2)-p2)<=tol for r in PT[tf]): hit+=1
    L=PT[tf]; yrs=(L[-1][1]-L[0][0])/1440/365
    print(f"  {tf}: あなたの推進線 {len(U)} 本のうち同じ線 {hit} 本 ｜ 自動の線 年 {len(L)/yrs:.0f} 本・割れ 週 {sum(1 for r in L if r[7])/yrs/52:.2f} 回")
