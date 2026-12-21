import sys,json,itertools,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_fit.py').read().split('VAR=')[0])
import collections; R=collections.Counter()
for l,s,te in sorted(U,key=lambda x:x[2]):
    big='H4' if l['tf'] in('H4','D1') else 'H1'; tfs=('H4','H1') if big=='H4' else ('H1','M15'); span=(60 if big=='H4' else 15)*1440
    a1,a2=sorted([(l['t1'],l['p1']),(l['t2'],l['p2'])]); A4=F['H4'].atr.values[F['H4'].J.searchsorted(te,'right')-1]
    L=pivots(('H4','H1','M15'),te,-s,span)
    m1=min(L,key=lambda x:abs(x[0]-a1[0])+abs(x[1]-a1[1])/A4*240) if L else None
    m2=min(L,key=lambda x:abs(x[0]-a2[0])+abs(x[1]-a2[1])/A4*240) if L else None
    piv_ok=lambda a,mm: mm and abs(mm[0]-a[0])<=240 and abs(mm[1]-a[1])<=0.2*A4
    X=F['H1']; J=X.J.values; j=np.searchsorted(J,te,'right')-1; cl=X.c.values
    line=lambda t: a1[1]+(a2[1]-a1[1])/(a2[0]-a1[0])*(t-a1[0])
    ib=np.searchsorted(J,a2[0]); xs=np.arange(ib+1,j+1)
    broken=len(xs) and ((s*cl[xs])<(s*line(J[xs])-0.3*A4)).any()
    tr=trend4(te)
    why=[]
    if not piv_ok(a1,m1): why.append('点1が自動の山谷にない')
    if not piv_ok(a2,m2): why.append('点2が自動の山谷にない')
    if broken: why.append('引いた時点でもう割れている')
    if tr!=s: why.append('H4(自動)は逆向き')
    for w in why: R[(big,w)]+=1
    R[(big,'計')]+=1
    print(big,f(te),'買' if s>0 else '売',f"間{(a2[0]-a1[0])/1440:.1f}日",'|','・'.join(why) or '問題なし')
print(); [print(k,v) for k,v in sorted(R.items())]
