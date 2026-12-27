import json,sys,numpy as np
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
D=json.load(open(sys.argv[2])); O=json.load(open(sys.argv[1]))['objs']
dw=json.load(open(f'{SP}/review/data/dow_EURUSD_H4.json'))['st']
U=[l for l in O if l['type']=='t' and l.get('tf') in ('H4','D1')]
def val(t1,p1,t2,p2,t): return p1+(p2-p1)/(t2-t1)*(t-t1)
n=0;m=0;rows=[]
for l in U:
    te=l.get('rt') or max(l['t1'],l['t2']); a=sorted([(l['t1'],l['p1']),(l['t2'],l['p2'])])
    s=1 if a[1][1]>a[0][1] else -1
    lines=[r for tf in ('H4','D1') for r in D[tf] if r[0]<=te<r[1] and r[6]==s]
    if not lines: continue
    m+=1
    tol=0.0025
    hit=any(abs(val(r[2],r[3],r[4],r[5],te)-val(*a[0],*a[1],te))<tol and abs(val(r[2],r[3],r[4],r[5],te-1440)-val(*a[0],*a[1],te-1440))<tol for r in lines)
    n+=hit
print(f'あなたの H4・日足の線 {len(U)} 本、そのとき同じ向きの自動線あり {m} 本、うち一致 {n}')
